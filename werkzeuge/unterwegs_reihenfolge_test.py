#!/usr/bin/env python3
"""Test «Unterwegs» ordnen und Symbole 🎒 / 📋 (Teil 639zzzzzzzzzzzzzu, 639zzzb; Besitzer 20.12.2026).

  1. Quelltext (quelle/, ohne Browser): kein 📁 mehr für den Digitalen Rucksack, kein 🎒 mehr für die Packlisten
  2. Browser (Playwright, iPhone 13 = 390 px), MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port):
     a. Mehr › «Unterwegs» ab Werk: Rucksack, Karte, Wetter, Claude, Radio, Bauen, Almanach, Morse, Tour-Video (was da ist)
     b. «✎ Reihenfolge»: ↑ ↓ bei jedem Eintrag, ein Tipp auf einen Eintrag öffnet nichts, × bricht ab (nichts gespeichert)
     c. ↑ ↓ + «Fertig» speichert (Server und nach Neuladen gleich); ausgeblendete Einträge behalten ihren Platz
     d. «Zurücksetzen» = ab Werk (auch nach Neuladen)
     e. ein Benutzer ohne Administrator-Recht sieht «✎» nicht, POST /api/more/order = 403
     f. Symbole: Zeile Rucksack 🎒, /tausch 🎒, Kachel / Seite Packlisten 📋, Anleitung, Einstellungen, Favoriten-Katalog
     g. keine JavaScript-Fehler, die Seite ist nicht breiter als 390 px
  3. Pi-Fenster (Ersatz-tkinter aus lupe_test): Knopf «🎒 Digitaler Rucksack ↗» unter Mehr, kein 📁; Favoriten bekommen 🎒 / 📋 (Umzug)

  python3 werkzeuge/unterwegs_reihenfolge_test.py [--datei X.py] [--bilder ORDNER] [--nur-quelle]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Uw-" + base64.b16encode(os.urandom(5)).decode().lower()
GAST_PW = "Gast-" + base64.b16encode(os.urandom(4)).decode().lower()
FEHLER = []
AB_WERK = ["/tausch", "/karte", "/wetter", "/claude", "/radio", "/build", "/almanach", "/morse", "/wandern/video", "/folge"]   # /folge: 22.12.2026 «🎒 Folge mir», neu = ans Ende (Entscheid 20.12.2026)
R, F, P = "\U0001F392", "\U0001F4C1", "\U0001F4CB"     # 🎒 Rucksack, 📁 Ordner (alt), 📋 Packlisten


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


def warte(fn, t=15, schritt=0.3):
    t_ = time.time() + t
    while time.time() < t_:
        v = fn()
        if v:
            return v
        time.sleep(schritt)
    return fn()


# ---- 1. the source -------------------------------------------------------------------------------------------------------------------
RUCKSACK_RE = re.compile(r"tausch|rucksack|backpack|file exchange|sac à dos|zaino|satgados|satg «", re.I)
# 🎒 right before a name of the packing lists (also «🎒 " + tr(…)», a tag between)
PACK_RE = re.compile("\U0001F392" + r'\s*(?:<[^>]*>\s*)*(?:"\s*\+\s*\w*\(?"?)?(?:packlist|packing list|__PACK__|liste di cose|listes de bagages|glistas|liste\b)', re.I)
# 📁 that means a real folder (stays): new folder, a folder row / crumb, the folder «🤖 Claude», a folder in a select
ORDNER_OK = ("📁+ ", '"📁+', "📁 \" + S.folder", "› 📁 \" + d.name", "Folder «🤖 Claude»", 'el("div", "th", "📁")', 'E("div", "rk-th", "📁")',
             'th = el("div", "th", "📁")', '"tz-it tz-dir"')
# 🎒 next to the packing lists that is not their symbol: the packed weight, Claude's old path (still understood), its selftest
PACK_OK = ('"#pl-pack"', "CCB_PACK_ALIAS", 'ccb_parse("🎒 Packlisten/Wandern.csv")', "before 🎒, still understood")


def teil_quelle():
    print("Quelltext (quelle/)", flush=True)
    bad_r, bad_p = [], []
    for f in sorted(glob.glob(os.path.join(REPO, "quelle", "*.py"))):
        b = os.path.basename(f)
        if b.startswith("000_"):                           # the list of changes (history)
            continue
        for n, line in enumerate(open(f, encoding="utf-8"), 1):
            s = line.strip()
            if s.startswith("#"):                          # comments / heads tell the history
                continue
            if F in line and RUCKSACK_RE.search(line) and not any(o in line for o in ORDNER_OK):
                if b == "639zzy_digitaler_rucksack.py" and "o(" in line:      # the judge's own test strings (old names in pieces)
                    continue
                bad_r.append("%s:%d %s" % (b, n, s[:110]))
            # 639zzw (the packing lists): every 🎒 is wrong except the packed weight; elsewhere 🎒 right before their name
            weiter = [line[m.end():m.end() + 40] for m in re.finditer(R, line)]       # what follows each 🎒
            if R in line and (PACK_RE.search(line) or (b == "639zzw_packlisten.py" and not all(RUCKSACK_RE.search(w) for w in weiter))) \
                    and not any(o in line for o in PACK_OK):
                bad_p.append("%s:%d %s" % (b, n, s[:110]))
    pruef(not bad_r, "kein 📁 mehr für den Digitalen Rucksack (%d): %s" % (len(bad_r), " | ".join(bad_r[:6])))
    pruef(not bad_p, "kein 🎒 mehr für die Packlisten (%d): %s" % (len(bad_p), " | ".join(bad_p[:6])))


# ---- 3. the Pi window ----------------------------------------------------------------------------------------------------------------
def teil_fenster(datei):
    print("Pi-Fenster (Ersatz-tkinter)", flush=True)
    src = open(os.path.join(HIER, "lupe_test.py"), encoding="utf-8").read()
    exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})
    home = tempfile.mkdtemp(prefix="mw_uw_tk_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_uw_tk", "__file__": os.path.abspath(datei)}
    try:
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        App, CFG, tkm = ns["App"], ns["CFG"], sys.modules["tkinter"]
        CFG["lang"] = "de"
        a = object.__new__(App)
        W = type(tkm.Frame()).__mro__[1]
        W.grid_slaves = lambda self, *a_, **k_: []
        W.winfo_children = lambda self: []
        n0 = len(W.made)
        a._tk_more_bar(tkm.Frame())
        tx = [str(w.cget("text")) for w in W.made[n0:] if w.cget("text")]
        pruef(any(t.startswith(R + " ") and "Rucksack" in t for t in tx), "Fenster: Knopf «🎒 Digitaler Rucksack ↗» unter Mehr")
        pruef(not any(F in t for t in tx), "Fenster: kein 📁 in der Leiste «Mehr» (%s)" % [t for t in tx if F in t])
        fm = {"admin": [{"k": "page:/tausch", "l": "Rucksack", "i": F}, {"k": "page:/tausch/packlisten", "l": "Packlisten", "i": R}]}
        n = ns["fav_icon_mig"](fm)
        pruef(n == 2 and fm["admin"][0]["i"] == R and fm["admin"][1]["i"] == P, "Favoriten: gespeicherte Symbole werden 🎒 / 📋 (%s)" % fm)
        pruef(ns["unterwegs_order"]([]) == AB_WERK, "Reihenfolge ab Werk im Programm (%s)" % ns["unterwegs_order"]([]))
    except Exception as e:
        import traceback
        traceback.print_exc()
        pruef(False, "Fenster: %s" % e)
    finally:
        shutil.rmtree(home, ignore_errors=True)


# ---- 2. the browser ------------------------------------------------------------------------------------------------------------------
JS_ORDER = """() => [...document.querySelectorAll('main section.mg-travel .mgl > .mi:not(.sg-mehr)')].map(a => ({k: (a.getAttribute('href') || a.id).split(/[?#]/)[0],
  h: a.hidden, i: ((a.querySelector(':scope > i') || {}).textContent || '').trim()}))"""


def teil_browser(datei, port, bilder):
    print("Browser (390 px)", flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_uw_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % port
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def req(path, d=None, user="admin", pw=PASSWORT):
        H = {"Authorization": "Basic " + base64.b64encode((user + ":" + pw).encode()).decode(), "Content-Type": "application/json"}
        try:
            r = op.open(urllib.request.Request(base + path, data=json.dumps(d).encode() if d is not None else None, headers=H), timeout=15)
            raw = r.read()
            try:
                return r.status, json.loads(raw or b"{}")
            except ValueError:
                return r.status, raw.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read() or b"{}")
            except Exception:
                return e.code, {}
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw_:
            br = pw_.chromium.launch(args=["--no-proxy-server"])
            dev = dict(pw_.devices["iPhone 13"]); dev.pop("default_browser_type", None)
            ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, **dev)
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de')}catch(e){}")
            pg = ctx.new_page(); jsf = []
            pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
            weg = lambda: pg.evaluate("() => ['g2-ov','g2-spot','g2-bub','gd-card','mw-tip','mwq-pop'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); })")

            def mehr():
                pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_selector("#mo-ed", state="attached", timeout=20000)
                pg.wait_for_timeout(1500); weg()
                return pg.evaluate(JS_ORDER)
            # a. ab Werk
            o = mehr()
            ks = [x["k"] for x in o]
            pruef(ks == [k for k in AB_WERK if k in ks] and len(ks) >= 7 and ks[0] == "/tausch", "ab Werk: %s" % ks)
            pruef(next((x["i"] for x in o if x["k"] == "/tausch"), "") == R, "Zeile «Digitaler Rucksack» mit 🎒")
            pruef(pg.locator("#mo-ed").is_visible() and "Reihenfolge" in pg.inner_text("#mo-ed"), "Knopf «✎ Reihenfolge» sichtbar")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "unterwegs_ab_werk.png"))
            # b. edit: arrows, a tap opens nothing, × cancels
            pg.click("#mo-ed"); pg.wait_for_timeout(300)
            vis = [x for x in o if not x["h"]]
            n_ar = pg.evaluate("() => [...document.querySelectorAll('main section.mg-travel .mgl > .mi:not([hidden]) .mo-ar')].filter(e => e.getClientRects().length).length")
            pruef(n_ar == len(vis) and pg.locator("#mo-done").is_visible() and pg.locator("#mo-reset").is_visible() and pg.locator("#mo-x").is_visible(),
                  "Bearbeiten: ↑ ↓ bei jedem Eintrag (%d / %d), «Fertig», «Zurücksetzen», ×" % (n_ar, len(vis)))
            u0 = pg.url
            pg.locator("main section.mg-travel a.mi[href='/karte'] b").first.click(); pg.wait_for_timeout(1200)
            pruef(pg.url == u0 and pg.locator(".fx-win").count() == 0, "im Bearbeiten öffnet ein Tipp auf «Karte» nichts")
            pg.locator("main section.mg-travel a.mi[href='/almanach'] .mo-u").click(); pg.wait_for_timeout(200)
            moved = [x["k"] for x in pg.evaluate(JS_ORDER)]
            pg.click("#mo-x"); pg.wait_for_timeout(300)
            pruef(moved != ks and [x["k"] for x in pg.evaluate(JS_ORDER)] == ks and pg.locator("#mo-bar").is_hidden() and pg.locator(".mo-ar").count() == 0,
                  "× bricht ab: die alte Reihenfolge steht wieder, keine Pfeile")
            pruef(req("/api/more/order")[1].get("factory") is True, "× speichert nichts")
            # c. ↑ ↓ + Fertig
            # «Wetter» hidden like an entry that is switched off / not allowed: ↑ ↓ jump over it, it keeps its place
            pg.evaluate("() => { document.querySelector(\"main section.mg-travel a.mi[href='/wetter']\").hidden = true; }")
            pg.click("#mo-ed"); pg.wait_for_timeout(300)
            for _ in range(3):
                pg.locator("main section.mg-travel a.mi[href='/radio'] .mo-u").click(); pg.wait_for_timeout(150)
            pg.locator("main section.mg-travel a.mi[href='/build'] .mo-d").click(); pg.wait_for_timeout(150)
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "unterwegs_bearbeiten.png"))
            up_off = pg.evaluate("() => document.querySelector(\"main section.mg-travel a.mi[href='/radio'] .mo-u\").classList.contains('off')")
            neu = [x["k"] for x in pg.evaluate(JS_ORDER)]
            pg.click("#mo-done")
            ok_ = warte(lambda: pg.locator("#mo-bar").is_hidden(), 8)
            srv = req("/api/more/order")[1]
            soll = ["/radio", "/tausch", "/karte", "/wetter", "/claude", "/almanach", "/build", "/morse", "/wandern/video", "/folge"]
            pruef(bool(ok_) and up_off and neu == [k for k in soll if k in ks] and [k for k in srv.get("order") or [] if k in ks] == neu
                  and srv.get("factory") is False, "↑ ↓ + «Fertig»: gespeichert %s (Server %s)" % (neu, srv.get("order")))
            pruef(neu.index("/karte") < neu.index("/wetter") < neu.index("/claude"), "ausgeblendet («Wetter») behält seinen Platz: %s" % neu)
            o2 = mehr()
            pruef([x["k"] for x in o2] == neu, "nach Neuladen gleich (%s)" % [x["k"] for x in o2])
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "unterwegs_eigen.png"))
            # d. reset
            pg.click("#mo-ed"); pg.wait_for_timeout(300); pg.click("#mo-reset")
            warte(lambda: pg.locator("#mo-bar").is_hidden(), 8)
            pruef([x["k"] for x in pg.evaluate(JS_ORDER)] == ks and req("/api/more/order")[1].get("factory") is True, "«Zurücksetzen» = ab Werk")
            pruef([x["k"] for x in mehr()] == ks, "nach Neuladen ab Werk")
            # f. symbols
            pg.goto(base + "/tausch", wait_until="domcontentloaded"); pg.wait_for_selector(".tz-h h2", timeout=20000); pg.wait_for_timeout(1500); weg()
            h2 = pg.inner_text(".tz-h h2").strip()
            pk = pg.inner_text("#tz-pack").strip() if pg.locator("#tz-pack").count() else ""
            pruef(h2.startswith(R) and pk.startswith(P), "/tausch: Titel 🎒 (%r), Kachel Packlisten 📋 (%r)" % (h2[:30], pk[:30]))
            pg.goto(base + "/tausch/packlisten", wait_until="domcontentloaded"); pg.wait_for_selector(".pl-h h2", timeout=20000)
            pt = pg.locator(".pl-h", has=pg.locator("h2")).first.inner_text().strip()          # 5.25.0: das Symbol steht auf einem Quadrat vor dem Titel
            pruef(pt.startswith(P) and "Packlisten" in pt, "Seite Packlisten: Titel 📋 (%r)" % pt[:30])
            hp = req("/help")[1]
            hp = hp if isinstance(hp, str) else ""
            pruef(('id="tausch" data-icon="%s"' % R) in hp and ('id="packlisten" data-icon="%s"' % P) in hp and ("→ %s Digitaler Rucksack → %s Packlisten" % (R, P)) in hp
                  and 'id="start-mo"' in hp and "✎ Reihenfolge" in hp, "Anleitung: 🎒 Rucksack, 📋 Packlisten, Absatz «Unterwegs ordnen»")
            st_ = req("/settings")[1]
            st_ = st_ if isinstance(st_, str) else ""
            pruef(('{sec: "File exchange", title: "File exchange", ic: "%s"}' % R) in st_, "Einstellungen: Gruppe «Digitaler Rucksack» mit 🎒")
            pg.goto(base + "/fav", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
            cat = pg.evaluate("() => ((window.FAV_CAT || {}).pages || []).filter(p => p.k === 'page:/tausch').map(p => p.i)")
            pruef(cat == [R], "Favoriten: Seite «Digitaler Rucksack» mit 🎒 (%s)" % cat)
            # g.
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            mehr(); w2 = pg.evaluate("() => document.documentElement.scrollWidth")
            pruef(w <= 391 and w2 <= 391, "nicht breiter als 390 px (%s / %s)" % (w, w2))
            pruef(not jsf, "keine JavaScript-Fehler %s" % jsf[:3])
            ctx.close()
            # e. not an administrator
            r = req("/api/users", {"action": "add", "name": "Familie", "password": GAST_PW, "role": "family", "lang": "de"})
            pruef(r[0] == 200, "Benutzer «Familie» angelegt (%s)" % (r,))
            pruef(req("/api/more/order", {"reset": True}, "Familie", GAST_PW)[0] == 403
                  and req("/api/more/order", {"order": ["/radio"]}, "Familie", GAST_PW)[0] == 403, "Familie: POST /api/more/order = 403")
            ctx = br.new_context(http_credentials={"username": "Familie", "password": GAST_PW}, **dev)
            pg = ctx.new_page(); pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_selector("main section.mg-travel", timeout=20000)
            pg.wait_for_timeout(1500)
            pruef(pg.locator("#mo-ed").count() == 0, "Familie sieht «✎ Reihenfolge» nicht")
            ctx.close()
            br.close()
        if p.poll() is not None:
            FEHLER.append("MoveEye ist während des Tests abgestürzt")
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        logf.close()
        log = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Unterwegs ordnen, Symbole 🎒 / 📋")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5213)
    ap.add_argument("--bilder", default="")
    ap.add_argument("--nur-quelle", action="store_true")
    a = ap.parse_args()
    teil_quelle()
    if not a.nur_quelle:
        datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
        with socket.socket() as sk:
            try:
                sk.bind(("127.0.0.1", a.port))
            except OSError:
                sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
        teil_browser(datei, a.port, a.bilder)
        teil_fenster(datei)
    print("Unterwegs-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
