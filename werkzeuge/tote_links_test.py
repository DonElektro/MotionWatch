#!/usr/bin/env python3
"""Tote Links (Besitzer 29.11.2026: «Bei MoveEye führen viele Klicks ins Leere, seit die Menüs umgestellt wurden»).

Prüft, dass jeder interne Sprung von MoveEye ein Ziel hat – im Quelltext und im laufenden Programm:

  1. ohne Browser (immer):
     - jede Adresse im Quelltext (href, location.href, _open_page, "link" …) gehört zu einer Seite (Flask-Tabelle),
     - ?setting=<Einstellung> nennt eine Einstellung, die es gibt,
     - «Neu in …» (simulator3d/ui_gemeinsam.json «neu_ziele»): Seite, Einstellung, Abschnitt gibt es,
     - die Zeilen von «Mehr-Stil» (MS_PAGES) und die Seiten der Favoriten (FAV_PAGES) zeigen auf Seiten, die es gibt.
  2. mit Browser (--browser, Playwright; MoveEye ohne Fenster mit frischen Einstellungen, Demo-Kamera):
     - alle Links aller Seiten (Handy 390 px Experte, PC Einfach): keine Antwort 4xx / 5xx,
     - jeder Sprung mit #Anker, ?open=<Thema> oder ?setting=<Einstellung> (aus den Seiten UND aus dem Quelltext, dazu
       tabOpen("…") / msOpen("…") / keyOpen("…")) in Einfach UND Experte: danach ist das Ziel sichtbar (Unterseite von
       «Mehr-Stil» offen, Werkzeug gewählt, Abschnitt der Anleitung offen, Zeile der Einstellung im Bild) – sonst «ins Leere».
       Ziele, die nur mit verbundenem Simulator / Zusatzgerät erscheinen, zählen als Hinweis, nicht als Fehler (BEDINGT).

  python3 werkzeuge/tote_links_test.py                      # nur ohne Browser
  python3 werkzeuge/tote_links_test.py --browser            # dazu alles im Browser (gemessen ~6 min)
  python3 werkzeuge/tote_links_test.py --browser --zeigen --json /tmp/tote_links.json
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
import urllib.error
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import web_rauchtest as WR                                     # noqa: E402  (routen(): die Flask-Tabelle ohne Server)

PASSWORT = "Tote-" + base64.b16encode(os.urandom(6)).decode().lower()
FEHLER, WARN = [], []

# Adressen im Quelltext, die keine Seiten sind (Gerätedateien, Teile einer zusammengesetzten Adresse, fremde Dienste)
KEIN_LINK = ("/dev/", "/game", "/gopro/camera/", "/gopro/media/", "/x", "/tausch/dl", "/tausch/pack", "/tausch/bio", "/touren", "/cam_",
             "/info/bild", "/info/vote")   # 19.12.2026: /info/bild/<platz>.webp (Teil der Adresse); /info/vote ausgebaut, nur in «nicht mehr da»-Prüfungen
# Sprünge, deren Ziel es nur mit verbundenem Simulator / Zusatzgerät / eingeschalteter Funktion gibt: Hinweis statt Fehler
BEDINGT = {
    "/sim#c-hub": "Kachel «Simulator-Zentrale» erst mit verbundenem Simulator",
    "/sim#c-test": "Prüfstand erst mit verbundenem Simulator",
    "/sim#c-stoer": "Störungen erst mit verbundenem Simulator",
    "/sim#c-game": "Spiel erst mit verbundenem Simulator",
    "/sim#c-disc": "Entdeckungsbuch erst mit verbundenem Simulator",
    "/sim#c-parc": "Verfolgungs-Parcours erst mit verbundenem Simulator",
    "/sim#gw": "Spiel-Assistent erst mit verbundenem Simulator",
    "/diary#simcard": "Simulator-Karte im Tagebuch erst mit verbundenem Simulator",
    "/settings?open=grp:dev": "Gruppe «Entwickler» nur mit eingeschaltetem Entwickler-Bereich",
    "/settings#s=z%3Ahomepage": "Homepage-Einstellungen (ab 5.5.0 in der Gruppe «Entwickler») nur mit eingeschaltetem Entwickler-Bereich",
    "/settings?setting=dev_area": "nur im Entwickler-Bereich",
    "/tools#thcheck": "Wärmebild prüfen nur mit Wärmebild-Modul",
}


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def regel_rx(rule):
    s = re.escape(rule.rstrip("/") or "/")
    s = re.sub(r"<(?:([a-z]+):)?[A-Za-z_]+>", lambda m: ".+" if m.group(1) == "path" else "[^/]+", s)
    return re.compile("^" + s + ("/?$" if rule != "/" else "$"))


# ---------------------------------------------------------------------------------------------------------- 1. ohne Browser
# path: segments separated by exactly one «/» - unambiguous, so a long path that does not end in a quote ("/sys/…-*/x")
# costs linear time (the old «(?:[a-z0-9][…]*/?)*» backtracked exponentially: 20-min limit in CI with 4.48.0)
LIT = re.compile(r"""(?<![\w.])(["'`])(/(?:[a-z0-9][a-z0-9_\-.]*(?:/[a-z0-9][a-z0-9_\-.]*)*/?)?)((?:\?[^"'`#\s<>]*)?)((?:#[^"'`<>\\]*)?)\1""")
SPRUNG = re.compile(r"""\b(tabOpen|msOpen|keyOpen|newsGo)\(\s*["']([^"'\s][^"']*)["']""")


def quellen():
    """(Name, Text) der Teile in quelle/ - ohne quelle/ (Paket) die gebaute Datei"""
    q = sorted(glob.glob(os.path.join(REPO, "quelle", "*.py")))
    if q:
        return [(os.path.basename(p), open(p, encoding="utf-8").read()) for p in q]
    d = neueste()
    return [(os.path.basename(d), open(d, encoding="utf-8").read())]


def ns_laden(datei):
    """Einstellungen, Abschnitte, Mehr-Stil-Zeilen, Favoriten-Seiten aus der gebauten Datei (ohne Server)"""
    home = tempfile.mkdtemp(prefix="mw_tote_ns_")
    code = r'''
import json, os, sys
ns = {"__name__": "mw_tote", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
keys = sorted({k for lst in (ns["TOGGLES"], ns["SLIDERS"], ns["TEXTS"]) for _s, k, *_r in lst})
out = {"keys": keys, "sections": list(ns["SECTIONS"]), "ui": ns.get("UI_GEMEINSAM") or {},
       "ms": ns.get("MS_PAGES") or {}, "fav": [list(x) for x in ns.get("FAV_PAGES") or []]}
print("NS " + json.dumps(out, ensure_ascii=False))
'''
    r = subprocess.run([sys.executable, "-c", code, datei], capture_output=True, text=True, timeout=240,
                       env=dict(os.environ, MOTIONWATCH_HOME=home))
    shutil.rmtree(home, ignore_errors=True)
    for ln in r.stdout.splitlines():
        if ln.startswith("NS "):
            return json.loads(ln[3:])
    sys.exit("Einstellungen nicht gefunden:\n" + (r.stdout + r.stderr)[-3000:])


def statisch(datei, rules):
    """alle Sprünge im Quelltext -> (Liste der Ziele für den Browser, Namespace)"""
    rx = [regel_rx(r) for r in rules]
    first = {r.split("/")[1] for r in rules if len(r) > 1}
    ns = ns_laden(datei)
    keys, secs = set(ns["keys"]), set(ns["sections"])
    ziele = {}                                                     # URL -> [Orte]

    def seite_ok(p):
        return any(x.match(p) for x in rx)

    for name, text in quellen():
        for n, line in enumerate(text.splitlines(), 1):
            for m in LIT.finditer(line):
                _q, p, q, h = m.groups()
                seg = p.split("/")[1] if len(p) > 1 else ""
                if p != "/" and seg not in first or p.startswith(("/api/", "/static")) or p.startswith(KEIN_LINK) and p not in rules:
                    continue
                ort = "%s:%d" % (name, n)
                if p.endswith("/") and p != "/" and not seite_ok(p) and any(r.startswith(p) for r in rules):
                    continue                                       # Anfang einer zusammengesetzten Adresse ("/rec/file/" + name)
                if not seite_ok(p):
                    FEHLER.append("Quelltext %s: «%s» – keine Seite mit dieser Adresse" % (ort, p + q + h))
                    continue
                qs = urllib.parse.parse_qs(q[1:]) if q else {}
                k = (qs.get("setting") or [""])[0]
                if k and not k.endswith("="):
                    if k not in keys:
                        FEHLER.append("Quelltext %s: «%s» – Einstellung «%s» gibt es nicht" % (ort, p + q + h, k))
                if (h and len(h) > 1 and "=" not in h and "%" not in h and "' +" not in h) or ("open=" in q and not q.endswith("=")) \
                        or (k and not q.endswith("=")):
                    ziele.setdefault(p + q + h, []).append(ort)
            for m in SPRUNG.finditer(line):
                fn, v = m.groups()
                ort = "%s:%d" % (name, n)
                if fn == "keyOpen":
                    if v not in keys:
                        FEHLER.append("Quelltext %s: keyOpen(«%s») – Einstellung gibt es nicht" % (ort, v))
                    else:
                        ziele.setdefault("/settings?setting=" + urllib.parse.quote(v, safe=":"), []).append(ort)
                elif fn == "newsGo":
                    if v.startswith("/"):
                        ziele.setdefault(v, []).append(ort)
                else:
                    if v.startswith("sec:") and v[4:] not in secs and not v.endswith(":"):
                        FEHLER.append("Quelltext %s: %s(«%s») – Abschnitt gibt es nicht" % (ort, fn, v))
                    ziele.setdefault("/settings?open=" + urllib.parse.quote(v, safe=":"), []).append(ort)
    # «Neu in …» (beide Programme lesen dieselbe Datei; ab 5.27.0 «neu_punkte»)
    neu = [("neu_ziele %s" % v, z) for v, z in (ns["ui"].get("neu_ziele") or {}).items()]
    neu += [("neu_punkte %s:%s" % (v, p["id"]), p["ziel"]) for v, e in ((ns["ui"].get("neu_punkte") or {}).get("moveeye") or {}).items() for p in e.get("punkte") or []]
    for v, z in neu:
        ort = "ui_gemeinsam.json " + v
        if z.get("seite"):
            if not seite_ok(z["seite"].split("?")[0].split("#")[0]):
                FEHLER.append("%s: Seite «%s» gibt es nicht" % (ort, z["seite"]))
            else:
                ziele.setdefault(z["seite"], []).append(ort)
        if z.get("einstellung"):
            if z["einstellung"] not in keys:
                FEHLER.append("%s: Einstellung «%s» gibt es nicht" % (ort, z["einstellung"]))
            else:
                ziele.setdefault("/settings?setting=" + z["einstellung"], []).append(ort)
        if z.get("anker"):
            a = str(z["anker"])
            if a.startswith("sec:") and a[4:] not in secs:
                FEHLER.append("%s: Abschnitt «%s» gibt es nicht" % (ort, a))
            ziele.setdefault("/settings?open=" + urllib.parse.quote(a, safe=":"), []).append(ort)
    # «Mehr-Stil»: Zeilen mit eigener Adresse; Favoriten-Seiten
    for pg, groups in (ns["ms"] or {}).items():
        for _g, items in groups:
            for it in items:
                href = it[5] if len(it) > 5 else ""
                if href and not seite_ok(href.split("?")[0].split("#")[0]):
                    FEHLER.append("Mehr-Stil %s: Zeile «%s» → «%s» gibt es nicht" % (pg, it[0], href))
    for k, _i, _n, h in ns["fav"]:
        if not seite_ok(h.split("?")[0].split("#")[0]):
            FEHLER.append("Favoriten: Seite «%s» (%s) gibt es nicht" % (h, k))
    return ziele, ns


# ---------------------------------------------------------------------------------------------------------- 2. im Browser
# [href, absolute, text] of every link a user can reach: not hidden (closed <details> count - one tap opens them), no downloads
SAMMELN_JS = r"""() => { const reach = a => { for (let p = a; p && p !== document.body; p = p.parentElement) {
    if (p.hidden || p.closest('#ms-hide')) return false; const cs = getComputedStyle(p); if (cs.display === 'none' && !(p.parentElement && p.parentElement.tagName === 'DETAILS' && !p.parentElement.open)) return false; }
    return true; };
  return [...document.querySelectorAll('a[href]')].filter(a => !a.hasAttribute('download') && reach(a)).map(a => [a.getAttribute('href'), a.href,
  (a.innerText || a.title || a.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 50)]); }"""
# pages whose parts follow the address (#teach, #drucken, #refscan …): their own links #x switch the part
HASH_SEITEN = ("/servo", "/build", "/tools", "/almanach", "/almanach/", "/tausch/packlisten", "/case")
# pages that show someone else's page (preview of the homepage on the webspace): their links lead there, not into MoveEye
FREMD_SEITEN = ("/startbilder/vorschau",)
# links that answer «closed» on purpose while the function is off (games not open for guests)
BEDINGT_LINK = {"/spiele": "Spiele für Gäste erst nach «Alle Spiele öffnen»"}

# is the target of a jump in sight? (the page had time to open it)
ZIEL_JS = r"""
(t) => {
  const vis = el => { if (!el || !el.isConnected || el.closest('#ms-hide')) return false;
    for (let p = el; p && p !== document.body; p = p.parentElement) { if (p.hidden) return false;
      if (p.tagName === 'DETAILS' && !p.open && p !== el) { const s = p.querySelector(':scope > summary'); if (!(s && s.contains(el))) return false; }
      const cs = getComputedStyle(p); if (cs.display === 'none' || cs.visibility === 'hidden') return false; }
    const r = el.getBoundingClientRect(); return r.height > 0 && r.bottom > 0 && r.top < innerHeight; };
  const sub = document.body.classList.contains('ms-sub'), pageEl = document.getElementById('ms-page');
  const inSub = el => sub && pageEl && el && pageEl.contains(el);
  const marked = () => [...document.querySelectorAll('#ms-list .mi.mw-hl')].some(vis);       // a whole group: its first row marked
  const ok = els => els.some(e => inSub(e) || vis(e)) || (els.some(e => e.classList.contains('grp')) && marked());
  if (t.kind === 'hash') {
    const h = t.v;
    if (/^s=/.test(h)) return {ok: sub, why: 'Unterseite'};
    // pages whose tabs follow the address (#teach on /servo, #drucken on /build)
    if (location.pathname === '/servo' && ['teach', 'test', 'diag'].includes(h)) return {ok: true, da: true};
    if (location.pathname === '/build' && typeof G === 'object' && G && G.tab === h) return {ok: true, da: true};
    const els = [h, 'c-' + h, 'h-' + h].map(x => document.getElementById(x)).filter(Boolean);
    document.querySelectorAll('[data-view]').forEach(e => { if (e.dataset.view === h || e.dataset.secview === h) els.push(e); });
    return {ok: ok(els), da: els.length > 0, ms: !!(window.msFind && window.msFind(h))};
  }
  if (t.kind === 'open') {
    // /recordings?open=<file>&day=…: the jump opens the player - exactly this recording (the page falls back to the first one), not a topic
    if (location.pathname === '/recordings') { const m = document.getElementById('modal'), it = typeof ML === 'object' && ML[modalIdx];
      return {ok: !!(m && !m.hidden && m.getClientRects().length && it && it.name === t.v), da: typeof items === 'object' && items.some(x => x.name === t.v)}; }
    const els = [...document.querySelectorAll('[data-view]')].filter(e => e.dataset.view === t.v || e.dataset.secview === t.v);
    return {ok: ok(els), da: els.length > 0, ms: !!(window.msFind && window.msFind(t.v))};
  }
  const els = [...document.querySelectorAll('[data-key]')].filter(e => e.dataset.key === t.v);
  return {ok: ok(els), da: els.length > 0};
}
"""


def http_status(base, url):
    req = urllib.request.Request(url if url.startswith("http") else base + url, method="GET")
    req.add_header("Authorization", "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode())
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with op.open(req, timeout=25) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return -1


def pruefungen(url):
    u = urllib.parse.urlsplit(url)
    out = []
    if u.fragment and u.fragment != "":
        out.append({"kind": "hash", "v": urllib.parse.unquote(u.fragment)})
    qs = urllib.parse.parse_qs(u.query)
    if qs.get("open"):
        out.append({"kind": "open", "v": qs["open"][0]})
    if qs.get("setting"):
        out.append({"kind": "setting", "v": qs["setting"][0]})
    return out


def browser(datei, rules, ziele, a):
    from playwright.sync_api import sync_playwright
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_tote_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False, "tip_of_day": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    bericht = {"links": {}, "ziele": {}}
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            if http_status(base, "/manifest.webmanifest") == 200:
                break
            time.sleep(1)
        seiten = sorted({r for r in rules if "<" not in r and not r.startswith(("/api", "/static", "/na/", "/nt/", "/sim/", "/k/"))
                         and not any(x in r for x in WR.LANGSAM) and not r.lower().endswith(WR.DATEI_ENDUNG + (".glb", ".html"))
                         and r not in ("/rec/zip", "/almanach/vorlesen/ton", "/tools/diag.zip", "/i18n", "/qr/print", "/karten/print")})
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(handy, einfach):
                ctx = br.new_context(viewport={"width": 390, "height": 844} if handy else {"width": 1366, "height": 900}, is_mobile=handy,
                                     has_touch=handy, http_credentials={"username": "admin", "password": PASSWORT}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de')}catch(e){}")
                ctx.request.post(base + "/api/ui_simple", data=json.dumps({"on": einfach}), headers={"Content-Type": "application/json"})
                # nothing gets switched: every write of the pages is answered here (the jumps only read)
                ctx.route("**/*", lambda route, req: route.fulfill(status=200, content_type="application/json", body='{"ok": false}')
                          if req.method not in ("GET", "HEAD") and "/api/ui_simple" not in req.url else route.continue_())
                return ctx
            # 2a. the links of every page
            for handy, einfach, name in (() if a.ohne_links else ((True, False, "Handy Experte"), (False, True, "PC Einfach"))):
                ctx = kontext(handy, einfach)
                for s in seiten:
                    pg = ctx.new_page()
                    pg.on("dialog", lambda d: d.dismiss())
                    if s in FREMD_SEITEN:
                        pg.close(); continue
                    try:
                        pg.goto(base + s, wait_until="domcontentloaded", timeout=30000)
                        pg.wait_for_timeout(1200)
                        for href, absu, txt in pg.evaluate(SAMMELN_JS):
                            if not absu.startswith(base) or href.startswith(("#mwi-", "javascript:", "data:", "blob:")):
                                continue
                            if href.startswith("#") and s in HASH_SEITEN:
                                continue
                            if href.startswith("#"):                   # on the same page (also inside an overlay): the anchor exists
                                h = urllib.parse.unquote(href[1:])
                                if h and "=" not in h and not pg.evaluate("h => !!(document.getElementById(h) || document.getElementsByName(h).length)", h):
                                    FEHLER.append("%s %s: Anker «%s» (%s) gibt es auf der Seite nicht" % (name, s, href, txt))
                                continue
                            u = absu[len(base):]
                            if u.startswith(s + "#") and u[len(s) + 1:].startswith(("mwi-",)):
                                continue
                            e = bericht["links"].setdefault(u, {"von": [], "text": txt})
                            if len(e["von"]) < 4 and s not in e["von"]:
                                e["von"].append(s)
                    except Exception as ex:
                        WARN.append("%s %s: %s" % (name, s, ex.__class__.__name__))
                    pg.close()
                ctx.close()
            for u, e in sorted(bericht["links"].items()):
                pfad = u.split("#")[0]
                if pfad.startswith(("/api/", "/rec/", "/tausch/dl", "/build/datei", "/build/alle.zip")) or pfad.endswith((".zip", ".pdf", ".3mf", ".gpx")):
                    continue
                c = http_status(base, pfad)
                e["status"] = c
                if (c >= 400 or c < 0) and pfad in BEDINGT_LINK:
                    WARN.append("Link «%s» -> %s – bedingt: %s" % (u, c, BEDINGT_LINK[pfad]))
                elif c >= 400 or c < 0:
                    FEHLER.append("Link «%s» (%s, auf %s) -> %s" % (u, e["text"], ", ".join(e["von"]), c))
                if pruefungen(u):
                    ziele.setdefault(u, []).append("Seite " + ", ".join(e["von"]))
            # 2b. every jump to an anchor / topic / setting: is the target in sight afterwards?
            todo = {u: o for u, o in ziele.items() if pruefungen(u) and (not a.nur or a.nur in u)}
            for einfach in (True, False):
                ctx = kontext(True, einfach)
                for u, orte in sorted(todo.items()):
                    pr = pruefungen(u)
                    pg = ctx.new_page(); jsf = []
                    pg.on("pageerror", lambda ex, jsf=jsf: jsf.append(str(ex)[:200])); pg.on("dialog", lambda d: d.dismiss())
                    res = None
                    try:
                        pg.goto(base + u, wait_until="domcontentloaded", timeout=30000)
                        for _w in range(14 if u in BEDINGT else 30):  # up to 9 s: the pages build their parts first
                            pg.wait_for_timeout(300)
                            try:
                                res = [pg.evaluate(ZIEL_JS, c) for c in pr]
                            except Exception:                          # the page loads anew (e.g. «Einfach» -> «Experte»)
                                res = [{"ok": False, "err": "neu geladen"}]
                                continue
                            if all(x["ok"] for x in res):
                                break
                    except Exception as ex:
                        res = [{"ok": False, "err": ex.__class__.__name__}]
                    pg.close()
                    modus = "Einfach" if einfach else "Experte"
                    z = bericht["ziele"].setdefault(u, {"orte": orte[:4]})
                    z[modus] = res
                    gut = all(x["ok"] for x in res)
                    if a.zeigen:
                        print("  %-8s %-60s %s" % (modus, u[:60], "ok" if gut else "INS LEERE %s" % res), flush=True)
                    if not gut:
                        msg = "%s: «%s» führt ins Leere (%s; von %s)" % (modus, u, "; ".join(
                            "%s %s: %s" % (c["kind"], c["v"], "Ziel fehlt" if not x.get("da") else "Ziel nicht sichtbar")
                            for c, x in zip(pr, res) if not x["ok"]), ", ".join(orte[:3]))
                        if u in BEDINGT:
                            WARN.append(msg + " – bedingt: " + BEDINGT[u])
                        else:
                            FEHLER.append(msg)
                    for x in jsf:
                        FEHLER.append("%s: «%s»: JavaScript-Fehler %s" % (modus, u, x))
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
        shutil.rmtree(tmp, ignore_errors=True)
    return bericht


def main():
    ap = argparse.ArgumentParser(description="Tote Links in MoveEye")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5187)
    ap.add_argument("--browser", action="store_true", help="dazu im Browser: Links aller Seiten, jeder Sprung in Einfach und Experte")
    ap.add_argument("--zeigen", action="store_true")
    ap.add_argument("--json", default="", help="Bericht als JSON schreiben")
    ap.add_argument("--nur", default="", help="nur Sprünge, deren Adresse diesen Text enthält (Fehlersuche)")
    ap.add_argument("--ohne-links", action="store_true", help="die Links der Seiten nicht sammeln (Fehlersuche)")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    rules = [r["rule"] for r in WR.routen(datei)]
    print("%d Adressen in %s" % (len(rules), os.path.basename(datei)), flush=True)
    ziele, _ns = statisch(datei, rules)
    print("Quelltext: %d Sprünge mit Anker / Thema / Einstellung" % len(ziele), flush=True)
    bericht = {}
    if a.browser:
        bericht = browser(datei, rules, ziele, a)
        print("Browser: %d Links, %d Sprünge geprüft" % (len(bericht.get("links", {})), len(bericht.get("ziele", {}))))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"fehler": FEHLER, "warn": WARN, "bericht": bericht}, f, ensure_ascii=False, indent=1)
    for w in WARN:
        print("HINWEIS: " + w)
    for x in FEHLER:
        print("FEHLER: " + x)
    print("Tote-Links-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
