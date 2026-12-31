#!/usr/bin/env python3
"""Test «eine Zeile weniger» (Teil 639o, 4.x): keine Leiste mehr unter den Reitern.

Startet MoveEye ohne Fenster mit der Demo und prüft mit Playwright (iPhone 13 und PC):
  1. auf jeder Seite mit Reitern: keine Zeile «Einfach | Experte · Darstellung» mehr (#mwbar ist ein kleiner Werkzeug-Teil in der
     Unterreiter-Zeile – ohne Unterreiter rechts in der Statuszeile), kein waagrechtes Scrollen, alles in 390 px
  2. Einstellungen: der Knopf «🎓 Experte» / «Einfach» neben 🔍, aria-pressed, ein Tipp schaltet (dieselbe Speicherung /api/ui_simple)
  3. Seiten mit nur einer Ansicht (Live, Mehr): kein Knopf
  4. Besitzer 20.12.2026: Live ohne «⇕» (die Statuszeile bekommt den Platz: am Handy 390 px mit dem ruhigen Chip-Satz
     🛡 Aus · Blinki · ✓ · 💰 · 👁 steht «👁 1» in der ersten Zeile; mit «🛡 Wachsam» darf es umbrechen, 💰 am Handy ohne Balken); auf Seiten mit Klappkarten (Schutz) öffnet «⇕» Alle zuklappen ·
     Meine Ansicht · Alle aufklappen (Nur Gruppen nicht als Zeile; langes Drücken auf «Meine Ansicht» klappt nur die Gruppen auf);
     Seiten ohne Klappkarten (Favoriten): kein «⇕» (ausgeblendet, nicht grau), kommt eine Klappkarte später dazu: «⇕» erscheint
  5. Einstellungen → Darstellung → «Symbole»: Zustand farbig / schlicht, die eigene Seite schaltet (body.icplain)
  6. Anleitung «Tipps & Tricks»: der neue Absatz in Deutsch, Englisch (/help) und Französisch, Italienisch, Rätoromanisch (/i18n/<L>.js?h=1)
  7. Pi-Fenster (Ersatz-tkinter): der runde Knopf 🎓 Einfach / Experte statt der Leiste (5.18.0), «Symbole» im Menü ☰
  8. keine JavaScript-Fehler
  9. Besitzer 20.12.2026 (Einst.-Übersicht am iPhone: «⇕» nur blau umrandet, kein Menü): auf JEDER Seite mit «⇕» (Einstellungen,
     eine Einstellungs-Unterseite, Schutz, Verlauf, Mehr, Sim) bei 390 und 430 px mit Touch: Tippen öffnet das Menü ganz sichtbar
     über allem (in <body>, fixed, im Bildschirm), «Alle aufklappen» wirkt und schliesst, langes Drücken auf «Meine Ansicht» =
     «Nur Gruppen», zweites Tippen auf «⇕» und Tippen daneben schliessen

  python3 werkzeuge/leiste_test.py [--datei X.py] [--bilder ORDNER]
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

# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Leiste-" + base64.b16encode(os.urandom(5)).decode().lower()
FEHLER = []


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


LAGE = """() => { const b = document.getElementById('mwbar'), m = document.getElementById('mwb-mode'), f = document.getElementById('mwb-fold');
  const vis = e => !!(e && e.getClientRects().length && !e.hidden && getComputedStyle(e).display !== 'none');
  const r = b && b.getBoundingClientRect();
  return {host: b ? (b.parentNode.matches('nav.subnav') ? 'subnav' : b.parentNode.matches('.chips') ? 'status' : b.classList.contains('inctl') ? 'kopf' : b.parentNode.tagName) : null,
          row: !!document.querySelector('header + #mwbar, main > #mwbar, body > #mwbar'), mode: vis(m) ? m.innerText.trim() : null, mlabel: m ? m.getAttribute('aria-label') : null, pressed: m ? m.getAttribute('aria-pressed') : null,
          fold: vis(f), find: !!(document.getElementById('ms-find') && document.getElementById('ms-find').parentNode === b),
          inside: !!(r && r.right <= innerWidth + 1 && r.left >= 0), doc: document.documentElement.scrollWidth, oldseg: !!document.querySelector('#mwbar .mwb-mode, #mwb-view')}; }"""


# the fold cards that «⇕» folds (639o items(): not .inline, not in help / status cards; without the row groups that LK_AUF of this
# test keeps open)
KARTEN = ("[...document.querySelectorAll('main details:not(.inline)')].filter(d => d.getClientRects().length && !d.matches('#ms-list details.lkm')"
          " && !d.closest('header,#mwbar,.pop,#viewmenu,#lv-menu,[role=dialog],.mwt-ov,#g2-tt,[data-mwb-skip]'))")
# owner 20.12.2026: the calm chip set of his phone screenshot - 🛡 Aus · Blinki · ✓ · 💰 11 % · 👁 1 (the rest hidden for the test)
RUHIG = """(w) => { window.CHIP_HOLD_MS = 0;
  if (!document.getElementById('lt-ruhig')) { const st = document.createElement('style'); st.id = 'lt-ruhig';
    st.textContent = 'header>.chips>.badge:not(#b-arm):not(#b-led):not(#b-ok):not(#b-ck):not(#b-view){display:none!important}'; document.head.appendChild(st); }
  const ok = document.getElementById('b-ok'), v = document.getElementById('b-view'), ck = document.getElementById('b-ck');
  if (ok) { ok.hidden = false; ok.classList.remove('vh'); if (ok.textContent !== '✓ alles ok') ok.textContent = '✓ alles ok'; }
  if (v && (v.hidden || v.classList.contains('vh'))) { v.hidden = false; v.classList.remove('vh'); v.textContent = '👁 1'; }   // (the test itself watches: «👁 1» of the page)
  if (ck) { ck.hidden = false; ck.classList.remove('vh'); }
  if (ck && !ck.querySelector('.ck-n')) { ck.className = 'badge ck-y'; ck.textContent = '💰';
    const n = document.createElement('span'), m = document.createElement('i'), f = document.createElement('b');
    n.className = 'ck-n'; n.textContent = '\u202f11\u202f%'; m.className = 'ck-mb'; f.style.width = '11%'; m.appendChild(f); ck.append(n, m); }
  if (w) { const ab = document.getElementById('b-arm'); if (ab) { ab.textContent = '🛡 Wachsam'; ab.className = 'badge grn guard'; } }   // owner 20.12.2026: «🛡 Wachsam» (as prText(): armed, watchful)
  if (window.mwChipPass) mwChipPass();
  const ckm = document.querySelector('#b-ck .ck-mb'), ckn = document.querySelector('#b-ck .ck-n');
  const top = id => { const e = document.getElementById(id); return e && e.getClientRects().length ? Math.round(e.getBoundingClientRect().top) : null; };
  return {arm: top('b-arm'), view: top('b-view'), ck: top('b-ck'), armTxt: (document.getElementById('b-arm') || {}).textContent,
          bar: !!document.getElementById('mwbar') && getComputedStyle(document.getElementById('mwbar')).display !== 'none',
          mb: !!(ckm && ckm.getClientRects().length && getComputedStyle(ckm).display !== 'none'), pct: ckn ? ckn.textContent.trim() : null,
          pr: getComputedStyle(document.querySelector('header>.chips')).paddingRight, sw: document.documentElement.scrollWidth}; }"""


def ruhig(pg, base, a):
    """owner 20.12.2026: Live at 390 px, the status chips open, protection off - «👁 1» in the first line (no ⇕ any more)"""
    pg.on("dialog", lambda d: d.accept())
    weg = "() => ['g2-ov','g2-spot','g2-bub','gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); })"
    aus = lambda: "Aus" in (pg.evaluate("() => (document.getElementById('b-arm') || {}).textContent || ''") or "")
    geschaltet = False
    if not aus():
        pg.evaluate("() => document.getElementById('b-arm').click()"); geschaltet = True
        for _ in range(20):
            if aus():
                break
            pg.wait_for_timeout(250)
    pg.evaluate("() => { localStorage.setItem('mw-hdr-chips', '1'); localStorage.setItem('mw-hdr-sum', '1'); }")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(3500); pg.evaluate(weg)
    r = None
    for _ in range(4):
        r = pg.evaluate(RUHIG, False); pg.wait_for_timeout(300)
    r = pg.evaluate(RUHIG, False)
    pruef("Aus" in (r["armTxt"] or "") and r["view"] is not None and r["ck"] is not None and abs(r["view"] - r["arm"]) <= 6 and abs(r["ck"] - r["arm"]) <= 6 and not r["bar"] and r["sw"] <= 391,
          "Handy Live 390 px (🛡 Aus · Blinki · ✓ alles ok · 💰 11 %% · 👁 1): «👁 1» in der ersten Zeile, kein ⇕ (%s)" % r)
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "leiste_handy_live_ruhig.png"), clip={"x": 0, "y": 0, "width": 390, "height": 330})
    # owner 20.12.2026: on the phone the 💰 chip without its mini bar (the number stays) - «👁 1» in line 1 also with «🛡 Wachsam»
    pruef(not r["mb"] and "11" in (r["pct"] or ""), "Handy: 💰-Chip ohne kleinen Balken, Prozentzahl bleibt (%s)" % r)
    r = pg.evaluate(RUHIG, True)
    # owner 20.12.2026 (later): with «🛡 Wachsam» «👁 1» may wrap to line 2 (fonts differ) - only no side scroll, no bar, all chips there
    pruef("Wachsam" in (r["armTxt"] or "") and r["view"] is not None and r["ck"] is not None
          and abs(r["ck"] - r["arm"]) <= 6 and not r["mb"] and r["sw"] <= 391,
          "Handy Live 390 px (🛡 Wachsam · Blinki · ✓ alles ok · 💰 11 %% · 👁 1): alles sichtbar, kein seitliches Wischen, 👁 darf umbrechen (%s)" % r)
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "leiste_handy_live_wachsam.png"), clip={"x": 0, "y": 0, "width": 390, "height": 330})
    pg.evaluate("() => { const s = document.getElementById('lt-ruhig'); if (s) s.remove(); localStorage.setItem('mw-hdr-sum', '0'); }")
    if geschaltet:                                           # back as before (the protection on again)
        pg.evaluate("() => document.getElementById('b-arm').click()"); pg.wait_for_timeout(500)


def teil_fenster(datei):
    print("Pi-Fenster (Ersatz-tkinter)", flush=True)
    src = open(os.path.join(HIER, "lupe_test.py"), encoding="utf-8").read()
    exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})
    home = tempfile.mkdtemp(prefix="mw_leiste_tk_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_leiste_tk", "__file__": os.path.abspath(datei)}
    try:
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        App, CFG, tkm = ns["App"], ns["CFG"], sys.modules["tkinter"]
        a = object.__new__(App)
        a.root = tkm.Frame(); a._lay = (True, False)
        called = []
        a._set_simple = lambda v: called.append(v)
        b = a._mwbar(tkm.Frame(), "settings")
        CFG["ui_simple"] = False
        mt = getattr(b, "_mw_text", "") if b is not None else ""      # 5.18.0: only 🎓 in a round button, the state in words (like aria-label)
        pruef(b is not None and ("Expert" in mt or "Experte" in mt), "Fenster: ein runder Knopf 🎓 Einfach / Experte statt der Leiste («%s»)" % mt)
        for fn in b.binds.get("<Button-1>", []):
            fn(None)
        pruef(len(called) == 1, "Fenster: ein Klick schaltet die Ansicht (%s)" % called)
        pruef(a._mwbar(tkm.Frame(), "sim") is None, "Fenster: Simulator (nur eine Ansicht) ohne Knopf")
        src570 = open(datei, encoding="utf-8").read()
        pruef('add_cascade(label=tr("Symbols")' in src570, "Fenster: «Symbole» im Menü ☰")
    except Exception as e:
        import traceback
        traceback.print_exc()
        pruef(False, "Fenster: %s" % e)
    finally:
        shutil.rmtree(home, ignore_errors=True)


VPOP = """() => { const v = document.getElementById('mwb-vpop'), b = document.getElementById('mwb-fold');
  const ids = ['all-close', 'all-mine', 'all-open'], vr = v.getBoundingClientRect();
  const sicht = ids.map(i => { const e = document.getElementById(i), r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    return r.width > 0 && x >= 0 && x <= innerWidth && y >= 0 && y <= innerHeight && e.contains(document.elementFromPoint(x, y)); });
  return {offen: !v.hidden, sicht: sicht, innen: vr.left >= 0 && vr.top >= 0 && vr.right <= innerWidth + 1 && vr.bottom <= innerHeight + 1,
    body: v.parentNode === document.body, pos: getComputedStyle(v).position, exp: b.getAttribute('aria-expanded')}; }"""


def menue_ueberall(pg, base, name):
    """«⇕» on every page that has it: tap opens it visibly, an entry works, long press = groups only, tap again / beside closes"""
    weg = "() => { ['g2-ov','g2-spot','g2-bub','gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); document.querySelectorAll('.nws').forEach(e => e.remove()); }"
    mitte = lambda sel: pg.evaluate("s => { const e = document.querySelector(s); if (!e || !e.getClientRects().length) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
    for path in ("/settings", "/settings#unter", "/protect", "/recordings", "/more", "/sim"):
        pg.goto(base + path.split("#")[0], wait_until="domcontentloaded"); pg.wait_for_timeout(3000); pg.evaluate(weg)
        if path.endswith("#unter"):                       # a sub-page of Einstellungen (the first group row)
            r = mitte("#ms-list .mi")
            if r:
                pg.touchscreen.tap(*r); pg.wait_for_timeout(1500); pg.evaluate(weg)
        f = mitte("#mwb-fold")
        if not f:
            pruef(path in ("/more", "/sim", "/settings#unter"), "%s %s: «⇕» da (nur wo es Klappkarten gibt)" % (name, path))
            continue
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(500)
        v = pg.evaluate(VPOP)
        pruef(v["offen"] and all(v["sicht"]) and v["innen"] and v["body"] and v["pos"] == "fixed" and v["exp"] == "true",
              "%s %s: Tippen auf «⇕» öffnet das Menü ganz sichtbar über allem (%s)" % (name, path, v))
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(400)
        pruef(not pg.evaluate(VPOP)["offen"], "%s %s: zweites Tippen auf «⇕» schliesst" % (name, path))
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(400)
        frei = pg.evaluate("""() => { const v = document.getElementById('mwb-vpop'), r = v.getBoundingClientRect();   // beside: a spot with nothing to tap
          for (let y = innerHeight - 12; y > 40; y -= 23) for (const x of [6, innerWidth - 6, innerWidth / 2]) {
            if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) continue;
            const e = document.elementFromPoint(x, y);
            if (e && !e.closest('button, a, input, select, textarea, summary, label, [onclick], [role=button], #g2-ov, .mi, .card')) return [x, y]; }
          return [6, innerHeight - 6]; }""")
        pg.touchscreen.tap(*frei); pg.wait_for_timeout(400); pg.evaluate(weg)
        pruef(not pg.evaluate(VPOP)["offen"], "%s %s: Tippen daneben schliesst" % (name, path))
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(400)
        a_ = mitte("#all-open")
        pruef(bool(a_), "%s %s: wieder geöffnet (%s, %s)" % (name, path, pg.url, pg.evaluate(VPOP)))
        if not a_:
            continue
        pg.touchscreen.tap(*a_); pg.wait_for_timeout(600)
        z = pg.evaluate("() => { const d = " + KARTEN + "; return [d.length, d.filter(x => x.open).length]; }")
        pruef(not pg.evaluate(VPOP)["offen"] and (z[0] == 0 or z[1] > 0), "%s %s: «Alle aufklappen» wirkt und schliesst das Menü (%s offen von %s)" % (name, path, z[1], z[0]))
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(300)                    # «Alle zuklappen» first, then the long press
        c_ = mitte("#all-close")
        if c_:
            pg.touchscreen.tap(*c_); pg.wait_for_timeout(500)
        pg.touchscreen.tap(*mitte("#mwb-fold")); pg.wait_for_timeout(400)
        m = mitte("#all-mine")
        pg.mouse.move(*m); pg.mouse.down(); pg.wait_for_timeout(900); pg.mouse.up(); pg.wait_for_timeout(500)
        tops = pg.evaluate("() => " + KARTEN + ".filter(d => !d.parentElement.closest('details')).map(d => d.open)")
        pruef(not tops or all(tops), "%s %s: langes Drücken auf «Meine Ansicht» = Nur Gruppen (die Gruppen offen: %s)" % (name, path, tops))
        pg.evaluate("() => { const v = document.getElementById('mwb-vpop'); if (!v.hidden) document.getElementById('mwb-fold').click(); MWB.fold('mine'); }")


def main():
    ap = argparse.ArgumentParser(description="Eine Zeile weniger")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5211)
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_leiste_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        H = {"Authorization": "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode(), "Content-Type": "application/json"}
        get = lambda path: op.open(urllib.request.Request(base + path, headers=H), timeout=15).read().decode("utf-8", "replace")
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        # 6. the manual in five languages
        h = get("/help")
        pruef(h.count("🎓 Experte") == 1 and "🎓 Expert»" in h and "Darstellung → Symbole" in h, "Anleitung Deutsch / Englisch: der neue Absatz")
        pruef("Menü «Darstellung» mit Symbole" not in h, "Anleitung: der alte Absatz («Menü Darstellung») ist weg")
        for L, w in (("fr", "Ma vue"), ("it", "La mia vista"), ("rm", "Mia vista")):
            js = get("/i18n/%s.js?h=1" % L)
            pruef("🎓" in js and "⇕" in js and w in js, "Anleitung %s: der neue Absatz in «Tipps & Tricks»" % L)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            dev = dict(pw.devices["iPhone 13"]); dev.pop("default_browser_type", None)
            for name, kw in (("handy", dict(dev)), ("pc", {"viewport": {"width": 1280, "height": 800}})):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, **kw)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-icons','color')}catch(e){}")
                ctx.add_init_script(LK_AUF)
                pg = ctx.new_page(); jsf = []
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                # 1. every page: no row
                for path in ("/settings", "/protect", "/", "/more", "/recordings", "/sim", "/fav"):
                    pg.goto(base + path, wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
                    l = pg.evaluate(LAGE)
                    pruef(l["host"] in ("subnav", "status", "kopf") and not l["row"] and not l["oldseg"] and l["inside"] and l["doc"] <= (391 if name == "handy" else 1281),
                          "%s %s: keine Leiste unter den Reitern, Werkzeuge in der %s-Zeile (%s)" % (name, path, l["host"], l))
                    if path in ("/", "/more"):
                        pruef(l["mode"] is None, "%s %s: nur eine Ansicht = kein Knopf Einfach / Experte" % (name, path))
                    if path == "/settings" and a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "leiste_%s_einstellungen.png" % name))
                # 2. the toggle
                pg.goto(base + "/settings", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
                l = pg.evaluate(LAGE)
                pruef(l["host"] == "subnav" and l["find"] and l["mode"] and l["mlabel"] == "Experte: an" and l["pressed"] == "true",   # 5.17: only 🎓 shows, the state in aria-label
                      "%s Einstellungen: «🎓 Experte» neben 🔍, aria-pressed=true (%s)" % (name, l))
                with pg.expect_navigation(timeout=20000):
                    pg.click("#mwb-mode")
                pg.wait_for_timeout(2500)
                l = pg.evaluate(LAGE)
                sv = json.loads(get("/api/ui_simple?page=settings")).get("on")
                pruef(l["mlabel"] == "Experte: aus" and l["pressed"] == "false" and sv is True, "%s: ein Tipp = «Einfach» (gespeichert: %s)" % (name, sv))
                with pg.expect_navigation(timeout=20000):
                    pg.click("#mwb-mode")
                pg.wait_for_timeout(2500)
                pruef(pg.evaluate(LAGE)["pressed"] == "true", "%s: noch ein Tipp = wieder «🎓 Experte»" % name)
                # 5. the symbols row
                pg.wait_for_selector("#ms-list .mi[data-ms='#mwb-icons-card']", timeout=15000)
                st = pg.evaluate("() => { const r = document.querySelector('#ms-list .mi[data-ms=\"#mwb-icons-card\"]'); return [r.closest('.mg').querySelector('.mgh').textContent, r.querySelector('.ms-st').textContent]; }")
                pruef(st == ["Darstellung", "farbig"], "%s: Zeile «Symbole» unter Darstellung, Zustand farbig (%s)" % (name, st))
                pg.locator("#ms-list .mi[data-ms='#mwb-icons-card']").click(); pg.wait_for_timeout(600)
                pg.locator("#mwb-icons-card .mwb-seg button").last.click(); pg.wait_for_timeout(400)
                pruef(pg.evaluate("() => document.body.classList.contains('icplain')"), "%s: «schlicht» gewählt (body.icplain)" % name)
                pg.locator("#ms-back").click(); pg.wait_for_timeout(1500)
                st = pg.evaluate("() => document.querySelector('#ms-list .mi[data-ms=\"#mwb-icons-card\"] .ms-st').textContent")
                pruef(st == "schlicht", "%s: die Zeile zeigt «schlicht»" % name)
                pg.evaluate("() => MWB.setIcons('color')")
                # 4. Live: no ⇕ (owner 20.12.2026)
                pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
                pg.evaluate("() => ['g2-ov','g2-spot','g2-bub','gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); })")
                l = pg.evaluate(LAGE)
                pruef(not l["fold"] and l["doc"] <= (391 if name == "handy" else 1281), "%s Live: kein «⇕» (Besitzer 20.12.2026) (%s)" % (name, l))
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "leiste_%s_live.png" % name))
                if name == "handy":
                    ruhig(pg, base, a)
                # 4b. a page with fold cards: ⇕ with the fold buttons
                pg.goto(base + "/protect", wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
                pg.evaluate("() => ['g2-ov','g2-spot','g2-bub','gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); })")
                l = pg.evaluate(LAGE)
                pruef(l["fold"] and l["inside"], "%s Schutz (Klappkarten): «⇕» da (%s)" % (name, l))
                pg.click("#mwb-fold"); pg.wait_for_timeout(400)
                m = pg.evaluate("() => [...document.querySelectorAll('#mwb-vpop button')].filter(b => !b.hidden).map(b => b.id)")
                pruef(m == ["all-close", "all-mine", "all-open"], "%s Schutz: Alle zuklappen · Meine Ansicht · Alle aufklappen (%s)" % (name, m))
                sicht = pg.evaluate("""() => ['all-close', 'all-mine', 'all-open'].map(i => { const b = document.getElementById(i), r = b.getBoundingClientRect(),
                    x = r.left + r.width / 2, y = r.top + r.height / 2; return x >= 0 && x <= innerWidth && y >= 0 && y <= innerHeight && b.contains(document.elementFromPoint(x, y)); })""")
                pruef(all(sicht), "%s Schutz: das Menü ist ganz zu sehen, nicht von der Unterreiter-Zeile abgeschnitten (%s)" % (name, sicht))
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "leiste_%s_schutz.png" % name))
                pg.click("#all-close"); pg.wait_for_timeout(500)
                op_ = pg.evaluate(KARTEN + ".map(d => d.open)")
                pruef(op_ and not any(op_), "%s Schutz: «Alle zuklappen» klappt zu (%s)" % (name, op_))
                pg.click("#mwb-fold"); pg.wait_for_timeout(300)
                b = pg.locator("#all-mine").bounding_box()
                pg.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2); pg.mouse.down(); pg.wait_for_timeout(900); pg.mouse.up(); pg.wait_for_timeout(500)
                tops = pg.evaluate(KARTEN + ".filter(d => !d.parentElement.closest('details')).map(d => d.open)")
                pruef(tops and all(tops), "%s Schutz: langes Drücken auf «Meine Ansicht» = die Gruppen offen (%s)" % (name, tops))
                pg.evaluate("() => MWB.fold('mine')")
                # 4c. a page without fold cards: no ⇕ (gone, not grey) - and it comes when a fold card comes later (no new load)
                pg.goto(base + "/fav", wait_until="domcontentloaded"); pg.wait_for_timeout(3000)
                pruef(not pg.evaluate(LAGE)["fold"], "%s Favoriten (nichts zum Klappen): kein «⇕»" % name)
                pg.evaluate("""() => { const h = [...document.querySelectorAll('main div')].find(e => e.getClientRects().length && getComputedStyle(e).display === 'block') || document.querySelector('main');
                    const d = document.createElement('details'); d.id = 'lt-spaet'; d.innerHTML = '<summary>Test</summary>x'; h.appendChild(d); }""")
                pg.wait_for_timeout(1000)
                pruef(pg.evaluate(LAGE)["fold"], "%s Favoriten: eine Klappkarte kommt später dazu – «⇕» erscheint" % name)
                pg.evaluate("() => document.getElementById('lt-spaet').remove()"); pg.wait_for_timeout(1000)
                pruef(not pg.evaluate(LAGE)["fold"], "%s Favoriten: Klappkarte wieder weg – «⇕» wieder ausgeblendet" % name)
                pruef(not jsf, "%s: keine JavaScript-Fehler %s" % (name, jsf[:3]))
                ctx.close()
            # 9. «⇕» on every page that has it, phone sizes with touch (owner 20.12.2026)
            for w_, h_ in ((390, 844), (430, 932)):
                kw = dict(dev); kw["viewport"] = {"width": w_, "height": h_}; kw["screen"] = {"width": w_, "height": h_}
                ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, **kw)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-icons','color')}catch(e){}")
                pg = ctx.new_page(); jsf = []
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                menue_ueberall(pg, base, "%d px" % w_)
                pruef(not jsf, "%d px «⇕»: keine JavaScript-Fehler %s" % (w_, jsf[:3]))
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
    teil_fenster(datei)
    print("Leiste-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
