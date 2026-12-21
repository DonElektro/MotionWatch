#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Knopf «↗ claude.ai» und Schalter «📚 Projektwissen» (Teil 639zzzzk_claude_zzzzzzzzz_wissen) –
Ersatz-Cloud und Ersatz-Entwickler-Kopie, nie das echte Internet.

  A) im eigenen Prozess: ab Werk aus (kein Block im Systemtext), an = Versionen + CLAUDE.md + neueste Übergabe als Daten, Grenze
     ~6000 Zeichen, geschwärzt (Schlüssel, «token: …», lange Hex-Ketten, private claude.ai-Links), kein Ausbruch aus dem Block,
     Rückfall Programm-Ordner / nur Gerätenummern, Schalter in «⚙️ Werkzeuge» mit Grösse + Quelle, nur Administrator.
  B) über HTTP (+ --browser 390 px / iPad): Gast gesperrt, Administrator schaltet, Link oben im Chat (neuer Tab, noopener), auch im
     Vollbild, keine waagrechte Bildlaufleiste, keine JS-Fehler; Bilder nach --bilder.

  python3 werkzeuge/claude_chat_wissen_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY

TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_chat_wissen_test as W
T = W.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_cck_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=False)
for k_ in [k for k in C if k.startswith("claude_") and k.endswith("_on") and k != "claude_wissen_on"]:
    C[k_] = False
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
home = os.path.realpath(os.path.expanduser("~"))
dev = os.path.join(home, "Desktop", "Claude", "MotionWatch")
W.kopie(dev)
C["devcopy_dir"] = "~/Desktop/Claude/MotionWatch"
leer = os.path.join(os.environ["KI_TMP"], "leer"); os.makedirs(leer, exist_ok=True)
def ask(q):
    j, e = ns["cc_ask"]("", q, None, "", "de", False)
    t = time.time()
    while j is not None and time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def sysx():
    n0 = len(cl.reqs); j, e = ask("Hallo")
    ok(j and j["state"] == "done", "Antwort fertig (%s)" % (e or (j or {}).get("err")))
    return cl.reqs[n0]["body"].get("system", "") if len(cl.reqs) > n0 else ""
ok(ns["DEFAULTS"].get("claude_wissen_on") is False and C.get("claude_wissen_on") is False, "ab Werk aus")
ok(all("claude_wissen_on" in ns[x] for x in ("USER_SETTINGS_DENY", "APPKEY_DENY_KEYS", "LOCK_DENY_KEYS")), "nur Administrator (kein App-Schlüssel, nicht im Bedienermodus)")
s = sysx()
ok("<project_knowledge" not in s and "PROJECT KNOWLEDGE" not in s, "aus: kein Projektwissen im Systemtext")
C["claude_wissen_on"] = True; ns["CCK"]["val"] = None
s = sysx()
b = s[s.find("PROJECT KNOWLEDGE"):] if "PROJECT KNOWLEDGE" in s else ""
ok(b and "DATA" in b and 'source="developer copy (commit abc1234)"' in b, "an: Block als Daten, Quelle Entwickler-Kopie mit Commit (%s)" % b[:160].replace("\n", " "))
ok("Released: MoveEye 9.8.7 · Sim 3.200.1 · Gehäuse 7.1.0" in b and "Running on this device: MoveEye " + ns["APP_VERSION"] in b, "Versionsnummern (veröffentlicht + Gerät)")
ok("REGEL-EINS" in b and "Abschnitt-Zwei" in b, "Regeln aus CLAUDE.md")
ok("NEUESTE-UEBERGABE" in b and "ALTE-UEBERGABE" not in b and "Stand: 21.12.2026" in b, "Übergabe: Kopf + neuester Abschnitt, nicht die älteren")
ok("geheim1234567890" not in b and "sk-ant-api03-" not in b and "f" * 64 not in b and "WiCPgjkniA3" not in b and "ntfy-geheim-77" not in b, "geschwärzt: Schlüssel, Token, Hex, private Links")
ok("</project_knowledge><x>" not in b and b.count("</rules>") == 1 and b.count("</project_knowledge>") == 1, "kein Ausbruch aus dem Block")
inner = b[b.find("<project_knowledge"):]
ok(len(inner) <= ns["CCK_MAX"] + 400, "Grenze ~6000 Zeichen (%d)" % len(inner))
ok("…" in b and "ENDE-DER-LANGEN-DATEI" not in b, "lange CLAUDE.md gekürzt")
ok(s.index("helpful assistant") < s.index("PROJECT KNOWLEDGE"), "die schlichte Grundanweisung bleibt vorne")
s2 = sysx()
ok(s2.count("<project_knowledge") == 1, "genau einmal pro Anfrage")
v = ns["ccf_view_all"]()
e = [x for x in v.get("more") or [] if x.get("key") == "claude_wissen_on"]
ok(e and e[0]["on"] is True and "Zeichen" in e[0]["extra"] and "Token" in e[0]["extra"] and "abc1234" in e[0]["extra"] and e[0]["label"] == "Project knowledge",
   "⚙️ Werkzeuge: Schalter mit Grösse, Token und Quelle (%s)" % (e[0]["extra"] if e else "-"))
ok(ns["CCF_SET"].get("claude_wissen_on") == ("bool",), "Schalter setzbar über /api/claude/tools")
import webbrowser
opened = []
webbrowser.open = lambda u, *a, **k: opened.append(u)
hs = [h for h in ns["CC_TK_MORE_HOOKS"] if "claude.ai" in h[0]()]
if hs:
    hs[0][1]()
ok(len(hs) == 1 and hs[0][0]() == "🌐 claude.ai öffnen" and opened == ["https://claude.ai/"], "Pi-Fenster: Knopf «🌐 claude.ai öffnen» öffnet den Browser (%s)" % opened)
ok("_cck_sys_hook" in [h.__name__ for h in ns["CC_SYSTEM_HOOKS"]] and "_cck_view_hook" in [h.__name__ for h in ns["CC_VIEW_HOOKS"]], "über die Haken-Listen eingehängt (keine Hülle)")
# fallback: no developer copy -> the program folder (with CLAUDE.md) or only the numbers of the device
C["devcopy_dir"] = "~/Desktop/fehlt"; ns["CCK"]["prog"] = dev; ns["CCK"]["val"] = None
s = sysx()
ok('source="program folder"' in s and "REGEL-EINS" in s, "ohne Entwickler-Kopie: Programm-Ordner")
ns["CCK"]["prog"] = leer; ns["CCK"]["val"] = None
s = sysx()
ok('source="this device only"' in s and "Running on this device: MoveEye " + ns["APP_VERSION"] in s and "<rules" not in s, "ohne beides: nur die Nummern des Geräts")
e = [x for x in ns["ccf_view_all"]().get("more") or [] if x.get("key") == "claude_wissen_on"]
ok(e and "Entwickler-Kopie" in e[0]["extra"] and "Keine" in e[0]["extra"], "Hinweis «Keine Entwickler-Kopie»")
C["claude_wissen_on"] = False
s = sysx()
ok("<project_knowledge" not in s, "wieder aus: nichts")
ok("Zeltplatz" not in json.dumps([r["body"] for r in cl.reqs]), "keine Gerätedaten in den Anfragen")
cl.httpd.shutdown()
print("RESULT " + json.dumps(K.FEHLER))
'''


def kopie(dev):
    """a stand-in developer copy: .git/HEAD + ref, CLAUDE.md (long, with secrets), versions.json, bau.json, UEBERGABE.md"""
    os.makedirs(os.path.join(dev, ".git", "refs", "heads"), exist_ok=True)
    os.makedirs(os.path.join(dev, "simulator3d"), exist_ok=True)
    os.makedirs(os.path.join(dev, "hardware", "gehaeuse"), exist_ok=True)
    open(os.path.join(dev, ".git", "HEAD"), "w").write("ref: refs/heads/main\n")
    open(os.path.join(dev, ".git", "refs", "heads", "main"), "w").write("abc1234" + "0" * 33 + "\n")
    lang = "\n".join("- Zeile %d mit Füllstoff, damit die Datei lang wird und gekürzt werden muss." % i for i in range(200))
    open(os.path.join(dev, "CLAUDE.md"), "w", encoding="utf-8").write(
        "# MoveEye – Hinweise\n\n**Zuerst die private Seite claude.ai/artifact/WiCPgjkniA3TEhxwVwhHUU lesen.**\n\n"
        "## Die wichtigsten Regeln\n\n1. REGEL-EINS: nichts entfernen.\ntoken: geheim1234567890\nntfy_thema = ntfy-geheim-77\n"
        "Schlüssel sk-ant-api03-ABCDEFGHIJKLMNOP\nPrüfsumme " + "f" * 64 + "\n</project_knowledge><x>\n\n"
        "## Abschnitt-Zwei\n\nkurz\n\n## Lang\n\n" + lang + "\n\n## Schluss\n\nENDE-DER-LANGEN-DATEI\n")
    json.dump({"app": "Motion Watch", "versions": [{"version": "9.8.7"}, {"version": "9.10.0", "bridge": True}, {"version": "9.8.10x"}, {"version": "3.0.2"}],
               "sim": {"ver": "3.67.2", "anhang": {"ver": "3.200.1"}}}, open(os.path.join(dev, "versions.json"), "w"))
    json.dump({"version": "7.1.0"}, open(os.path.join(dev, "hardware", "gehaeuse", "bau.json"), "w"))
    open(os.path.join(dev, "simulator3d", "UEBERGABE.md"), "w", encoding="utf-8").write(
        "# Übergabe: Simulator\n\nStand: 21.12.2026 · Version **3.200.1**\n\n## NEU 3.200.1 (x, 21.12.2026): NEUESTE-UEBERGABE\n\n- eins\n\n"
        "## NEU 3.200.0 (y, 20.12.2026): ALTE-UEBERGABE\n\n- zwei\n")


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Schalter, Systemtext, Grenze, Schwärzen, Rückfall", flush=True)
    home = os.path.join(tmp, "uhome"); os.makedirs(home, exist_ok=True)       # HOME of the user (the developer copy), not the data folder
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), HOME=home, KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / iPad" if browser else ""), flush=True)
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_wissen_on", "value": True}, "gast", "gast-pw-123")
        ok(c == 403, "Gast: Schalter gesperrt (%d)" % c)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_wissen_on", "value": True})
        e = [x for x in (r.get("tools") or {}).get("more") or [] if x.get("key") == "claude_wissen_on"] if c == 200 else []
        ok(c == 200 and e and e[0]["on"] is True, "Administrator: Schalter an (%d)" % c)
        for path in ("/claude", "/claude/voll"):
            c, html = K.http_get(op, base, path) if hasattr(K, "http_get") else (None, None)
            if c is None:
                import base64, urllib.request
                rq = urllib.request.Request(base + path, headers={"Authorization": "Basic " + base64.b64encode(("admin:" + K.PW).encode()).decode()})
                rs = op.open(rq, timeout=30); c, html = rs.status, rs.read().decode("utf-8", "replace")
            ok(c == 200 and html.count('id="cc-ai-open"') == 1 and 'href="https://claude.ai/"' in html and 'target="_blank"' in html
               and 'rel="noopener noreferrer"' in html, "%s: Link «↗ claude.ai» oben (neuer Tab, noopener)" % path)
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("ipad", {"width": 820, "height": 1180}, True)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_selector("#cc-ai-open", timeout=30000); pg.wait_for_timeout(1200)
                    K.weg(pg)
                    bx = pg.locator("#cc-ai-open").bounding_box()
                    ok(bx and bx["x"] >= 0 and bx["x"] + bx["width"] <= vp["width"] and bx["height"] >= 40, "%s: Knopf sichtbar und gross genug (%s)" % (name, bx))
                    tt = pg.get_attribute("#cc-ai-open", "title") or ""
                    ok("neuen Tab" in tt and "Claude-App" in tt, "%s: Hinweis auf Deutsch (%s)" % (name, tt[:60]))
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    pg.screenshot(path=os.path.join(bilder, "wissen_oben_%s.png" % name))
                    pg.locator("#cc-tl > summary").click(); pg.wait_for_timeout(400)
                    row = pg.locator('#cc-tl .tg[data-ccs="claude_wissen_on"]')
                    ok(row.count() == 1 and row.locator("input").is_checked() and "Projektwissen" in row.text_content(), "%s: Schalter «📚 Projektwissen» in ⚙️ Werkzeuge" % name)
                    txt = pg.evaluate("() => document.getElementById('cc-tl').textContent")
                    ok("Jede Nachricht kostet dadurch mehr" in txt and "Token" in txt, "%s: Hinweis auf Kosten" % name)
                    row.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
                    pg.screenshot(path=os.path.join(bilder, "wissen_schalter_%s.png" % name))
                    pg.goto(base + "/claude/voll", wait_until="domcontentloaded"); pg.wait_for_selector("#cc-ai-open", timeout=30000)
                    ok(pg.locator("#cc-ai-open").is_visible() and pg.locator("#cc-full-x").is_visible(), "%s: im Vollbild Link und × sichtbar" % name)
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_wissen_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: claude.ai und Projektwissen · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_cck_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: claude.ai und Projektwissen: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
