#!/usr/bin/env python3
"""Alle Untermenüs wie Radio (Besitzer 09.12.2026): EINE Hülle für jedes Untermenü im Web.

Entscheide (wörtlich): «Alle Untermenüs öffnen wie Radio (ganzer Bildschirm, Symbol + Titel oben links, rundes × oben rechts),
ohne Ausnahme; ein Test prüft jedes Untermenü.» und «Vollbild nur wenn Untermenüs so eingestellt sind!» – die Hülle ist die von
Teil 639zzzzx (MWFX: Fenster für Mehr-Seiten im Rahmen, #ms-page der Einstellungen, MWFX.level für Bereiche in einer Seite,
MWFX.panel für Inhalte auf Abruf); der Stil folgt Einstellungen → Darstellung → «Unterseiten» (mw-sheet):
«Ganze Seite» = der ganze Bildschirm über den Leisten, sonst Von unten / Mitte / Von der Seite.

31.12.2026 (moveeye-9, Teil A «Menüs als Seiten»): in Einstellungen, Schutz, Verlauf und Mehr ist die Hülle eine SEITE unter den Reitern (.fx-seite), egal was
gewählt ist: «‹ Zurück» oben links, darunter Symbol + grosser Titel, die Reiter bleiben sichtbar. Der Reiter Simulator behält die Fenster.

Das Inventar wird NICHT fest verdrahtet: der Test liest die Reiter und die Unterreiter (Übersicht / Spielen / Anleitung /
Werkzeuge …) aus der Seite, sammelt auf jeder Seite die Zeilen, die ein Untermenü öffnen (.mi, .tli, .tz-row, a.tz-card und
jeder Knopf / Link, dessen Text mit «›» endet), öffnet jede und darin (Seite im Rahmen) noch einmal jede Zeile. Neue Untermenüs
sind so von selbst dabei. Geprüft wird pro Untermenü:
  * es öffnet in der Hülle (.fx-win) – sonst rot (ausser es springt zu einem anderen Reiter: dort muss auch die Hülle offen sein,
    wenn die Adresse ein Untermenü nennt, z. B. /settings#s=…)
  * oben links Symbol (Text oder Bild) + Titel, oben rechts das runde × (44 px, rund), sichtbar und antippbar
  * «Ganze Seite»: deckt den Bildschirm, keine Leiste (Reiter) ist zu sehen; andere Stile: die Klasse des Stils
  * kein eigenes «‹ Zurück» / «‹ Mehr» oben im Untermenü sichtbar (die Hülle ersetzt es)
  * × schliesst: eine Ebene zurück (Titel wieder der vorherige) bzw. die Hülle ist zu, die Seite dieselbe
«Ganze Seite» und «Von unten» für alle Untermenüs, «Mitte» und «Von der Seite» stichprobenweise; Handy hoch (390 × 844),
dazu Stichproben Handy quer und PC.

  python3 werkzeuge/untermenues_wie_radio_test.py [--datei X.py] [--bilder ORDNER] [--schnell]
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
# 4.100.0 (Teil 639wm): dazu die Karten von «Mehr» (ab «Fragen & Assistenten») und «Werkzeuge» (section.kmc) – offen, damit die Zeilen antippbar sind
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('section.kmc > details:not([open]), #ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Untermenu-" + base64.b16encode(os.urandom(5)).decode().lower()
FEHLER = []
OK = []

# Zeilen, die KEIN Untermenü öffnen – nur mit Grund (Text der Zeile, Anfang genügt)
AUSNAHMEN = {
    "Beheben": "klappt die offenen Punkte des Schutzes auf der Seite auf (› / ⌄) – kein Untermenü",
    "TV-Anzeige": "Zeile mit Knöpfen («🔗 Link öffnen» öffnet die TV-Anzeige in einem neuen Reiter, «📋» kopiert) – kein Untermenü",
}
# Reiter, die keine Untermenü-Zeilen haben dürfen / nicht betroffen sind
FENSTER_REITER = ("/sim", "/")                                # hier bleiben die Fenster («Unterseiten»); sonst überall Seiten
REITER_OHNE = {"/": "Live bleibt, wie es ist (Kurzregel «Den Live-Reiter nicht ändern»; Live hat keine Zeilen)"}

ROWS_JS = r"""(doc) => { doc = doc || document;
  const v = e => { if (!e.getClientRects().length || (e.checkVisibility && !e.checkVisibility())) return false; const c = getComputedStyle(e); return c.visibility !== "hidden" && c.display !== "none"; };
  // (checkVisibility: not in a closed fold) a row = .tli / a.tz-card, or a row / button / link whose text ends with «›» (the sign for «opens a sub-menu»)
  const set = new Set([...doc.querySelectorAll("main .tli, main a.tz-card, main a[href]:is(.u-go,.u-tile,.u-pic)")]);     // u-…: the shared parts (639zzzzzzzzzzzzzva)
  const arrow = e => /\S\s*›\s*$/.test(e.textContent);
  doc.querySelectorAll("#ms-list .mi, main .mi, main .tz-row").forEach(e => { if (arrow(e)) set.add(e); });
  doc.querySelectorAll("main a[href], main button, main [role=button]").forEach(e => { if (arrow(e) && !e.closest(".mi,.tli,.tz-row,.tz-card")) set.add(e); });
  const out = [];
  const W = (doc.defaultView || window).innerWidth;
  [...set].forEach((e, i) => { if (!v(e) || e.closest(".sg-mehr, .fx-win, header, .ms-hidebox, [hidden]")) return;
    const q = e.getBoundingClientRect(); if (q.right <= 0 || q.left >= W) return;      // (parts parked out of sight)
    const t = e.textContent.replace(/\s+/g, " ").trim().slice(0, 70);
    const key = e.dataset.ms ? "ms:" + e.dataset.ms : e.dataset.k ? "k:" + e.dataset.k : e.id ? "id:" + e.id : e.getAttribute("href") ? "h:" + e.getAttribute("href")
              : "t:" + (e.querySelector("b") || e).textContent.replace(/\s+/g, " ").trim().slice(0, 40);
    out.push({i: out.length, t, key, href: e.getAttribute("href") || "", blank: e.getAttribute("target") === "_blank", dl: e.hasAttribute("download"),
              tag: e.tagName, sel: e.id ? "#" + CSS.escape(e.id) : "", ms: e.dataset.ms || "", k: e.dataset.k || ""}); });
  return out; }"""
# den n-ten sichtbaren Kandidaten markieren (gleiche Reihenfolge wie ROWS_JS) - danach mit [data-umt] anklicken
MARK_JS = ROWS_JS.replace("const out = [];", "const out = []; doc.querySelectorAll('[data-umt]').forEach(x => x.removeAttribute('data-umt'));").replace(
    "out.push({i: out.length,", "if (!hit && key === N) { e.setAttribute('data-umt', '1'); hit = true; } out.push({i: out.length,").replace(
    "(doc) => { doc = doc || document;", "([N]) => { const doc = document; let hit = false;").replace("return out; }", "return hit; }")

SHELL_JS = r"""() => {
  const vis = e => !!(e && e.getClientRects().length && getComputedStyle(e).visibility !== "hidden" && getComputedStyle(e).display !== "none");
  const w = [...document.querySelectorAll(".fx-win")].find(e => vis(e) && !e.classList.contains("fx-park")); if (!w) return null;
  const bar = w.querySelector(":scope > .fx-bar, :scope > #ms-bar"), ic = bar && bar.querySelector(":scope > .fx-ic"), b = bar && bar.querySelector(":scope > b");
  const x = w.querySelector(".fx-x"), r = w.getBoundingClientRect(), xr = x && x.getBoundingClientRect(), W = innerWidth, H = innerHeight;
  const hit = xr && document.elementFromPoint(xr.x + xr.width / 2, xr.y + xr.height / 2);
  const icr = ic && ic.getBoundingClientRect(), br = b && b.getBoundingClientRect();
  const tabs = [...document.querySelectorAll("header nav.nav a, header nav.subnav a, #mwbar")].filter(vis).filter(a => {
    const q = a.getBoundingClientRect(); if (q.width < 2 || q.bottom < 0 || q.top > H) return false;
    const e = document.elementFromPoint(Math.min(W - 1, Math.max(0, q.x + q.width / 2)), Math.min(H - 1, Math.max(0, q.y + q.height / 2))); return !!(e && (e === a || a.contains(e) || e.closest("header"))); }).length;
  // an own «‹ Zurück» / «‹ Mehr» at the top of the sub-menu (also inside the frame)
  const backs = []; const top = (r.top || 0) + 200;
  const scan = (doc, dy) => doc.querySelectorAll("a, button").forEach(e => { if (!vis(e) || e.closest(".fx-bar, #ms-bar")) return;
    const t = e.textContent.trim(); if (!/^‹\s*\S/.test(t) || /^‹\s*(›|\d)/.test(t)) return; const q = e.getBoundingClientRect();
    if (q.top + dy < top && q.bottom + dy > (r.top || 0)) backs.push(t.slice(0, 30)); });
  const f = w.querySelector(":scope > iframe"); let inner = null;
  if (f) { try { const d = f.contentDocument; if (d) { scan(d, f.getBoundingClientRect().top); inner = d.location.pathname + d.location.search + d.location.hash; } } catch (e) {} }
  else scan(w, 0);
  return {cls: [...w.classList].filter(c => /^fx-(full|bottom|mid|side|seite)$/.test(c)).join(""), id: w.id || w.className,
          rect: [r.left, r.top, r.width, r.height].map(Math.round), W, H,
          sp: (() => { const l = document.querySelector("#ls[data-m=spalte]"); if (!vis(l)) return [0, 0]; const q = l.getBoundingClientRect(); return l.dataset.s === "r" ? [0, Math.round(W - q.left)] : [Math.round(q.right), 0]; })(),
          ic: ic ? (ic.querySelector("svg, img") ? "[Bild]" : ic.textContent.trim()) : "", icl: icr ? Math.round(icr.left - r.left) : -1,
          title: b ? b.textContent.trim() : "", gross: b ? parseFloat(getComputedStyle(b).fontSize) : 0, kopf: Math.round(document.querySelector("header") ? document.querySelector("header").getBoundingClientRect().bottom : 0), tl: br ? Math.round(br.left - r.left) : -1, tt: br ? Math.round(br.top - r.top) : -1,
          x: xr ? [xr.left, xr.top, xr.width, xr.height].map(Math.round) : null, xround: x ? parseFloat(getComputedStyle(x).borderTopLeftRadius) >= Math.min(xr.width, xr.height) * 0.45 : false,
          xtxt: x ? x.textContent.trim() : "", xhit: !!(hit && x && (hit === x || x.contains(hit))), tabs, backs, inner,
          lv: (window.MWFX && MWFX.levels) ? MWFX.levels() : 0, path: location.pathname}; }"""


def pruef(ok, text):
    if ok:
        OK.append(text)
    else:
        print("  FEHLER " + text, flush=True)
        FEHLER.append(text)


def hulle_ok(s, modus, wo, vorher_titel=None):
    """die Prüfungen an einer offenen Hülle"""
    if not s:
        pruef(False, "%s: öffnet nicht in der Hülle (kein .fx-win)" % wo)
        return False
    ok = True
    def p(c, t):
        nonlocal ok
        pruef(c, "%s: %s" % (wo, t))
        ok = ok and c
    p(s["ic"] != "", "Symbol oben links (%r)" % s["ic"])
    p(s["title"] != "", "Titel oben links (%r)" % s["title"])
    if s["path"] not in FENSTER_REITER:
        rl, rt, rw, rh = s["rect"]; xl, xt, xw, xh = s["x"] or (999, 999, 0, 0)
        p(s["cls"] == "fx-seite" and s["xtxt"].startswith("‹ ") and xl - rl < s["W"] / 3 and xt - rt < 60 and xh >= 40 and xw >= 40, "eine Seite mit «‹ Zurück» oben links (%s, %r, %s in %s)" % (s["cls"], s["xtxt"], s["x"], s["rect"]))
        p(s["xhit"], "«‹ Zurück» antippbar (nichts liegt darüber)")
        p(s["gross"] >= 20 and s["icl"] < s["tl"], "grosser Titel (%s px), Symbol davor" % s["gross"])
        # neben dem Livebild als Spalte (moveeye-9, Teil B) beginnt die Seite gleich daneben, sonst ganz links; sie füllt den ganzen Rest
        l_, r_ = s["sp"]
        p(s["tabs"] >= 5 and abs(rt - s["kopf"]) <= 1 and (l_ <= rl <= l_ + 16 if l_ else rl <= 1) and (r_ <= s["W"] - rl - rw <= r_ + 16 if r_ else rl + rw >= s["W"] - 2) and rt + rh >= s["H"] - 2, "an derselben Stelle unter den Reitern (%d Reiter sichtbar, %s, Kopf bis %s)" % (s["tabs"], s["rect"], s["kopf"]))
        p(not s["backs"], "kein zweites «‹ Zurück» sichtbar (%s)" % s["backs"])
        if vorher_titel is not None:
            p(s["title"] != vorher_titel, "Titel wechselt auf das Untermenü (%r)" % s["title"])
        return ok
    p(0 <= s["icl"] < 80 and s["icl"] <= s["tl"], "Symbol links vor dem Titel (Symbol %s px, Titel %s px)" % (s["icl"], s["tl"]))
    p(bool(s["x"]) and s["xtxt"] in ("✕", "×") and s["xround"], "rundes × (%s, %r)" % (s["x"], s["xtxt"]))
    if s["x"]:
        xl, xt, xw, xh = s["x"]; rl, rt, rw, rh = s["rect"]
        p(xl + xw >= rl + rw - 40 and xt - rt < 90 and xw >= 40 and xh >= 40, "× oben rechts, mind. 40 px (%s in %s)" % (s["x"], s["rect"]))
        p(s["xhit"], "× antippbar (nichts liegt darüber)")
    p(not s["backs"], "kein eigenes «‹ Zurück» oben sichtbar (%s)" % s["backs"])
    if modus == "full":
        rl, rt, rw, rh = s["rect"]
        p(s["cls"] == "fx-full" and rl <= 1 and rt <= 1 and rw >= s["W"] - 2 and rh >= s["H"] - 2, "ganzer Bildschirm (%s, %s)" % (s["cls"], s["rect"]))
        p(s["tabs"] == 0, "keine Leiste sichtbar (%d Reiter sichtbar)" % s["tabs"])
    else:
        p(s["cls"] == "fx-" + modus, "Stil «%s» (%s)" % (modus, s["cls"]))
    if vorher_titel is not None:
        p(s["title"] != vorher_titel, "Titel wechselt auf das Untermenü (%r)" % s["title"])
    return ok


def main():
    ap = argparse.ArgumentParser(description="Alle Untermenüs wie Radio")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5287)
    ap.add_argument("--bilder", default="")
    ap.add_argument("--schnell", action="store_true", help="nur «Ganze Seite» Handy hoch")
    ap.add_argument("--runden", default="alle", choices=("alle", "ganz", "unten"),
                    help="ganz = «Ganze Seite» alle + Stichproben quer / PC; unten = «Von unten» alle + Stichproben Mitte / Von der Seite (CI: zwei Zeilen)")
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
    tmp = tempfile.mkdtemp(prefix="mw_untermenue_")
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
    t0 = time.time()
    inventar = {}                                               # Name -> Ergebnis (für die Liste am Schluss)
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            jsf = []

            def kontext(modus, vp):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, color_scheme="dark", viewport=vp,
                                     is_mobile=vp["width"] < 900, has_touch=vp["width"] < 900)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark');localStorage.setItem('mw-sheet','%s');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}"
                                    "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                                    "s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt{display:none!important}.mg-travel .mi.sg-r:not(#_):not(#_):not([hidden]){display:flex!important}';document.head.appendChild(s);});" % modus)
                ctx.add_init_script(LK_AUF)
                pg = ctx.new_page(); pg.set_default_timeout(15000)
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                pg.on("dialog", lambda d: d.dismiss())
                return ctx, pg

            def laden(pg, path):
                pg.goto(base + path, wait_until="domcontentloaded")
                try:
                    pg.wait_for_function("() => !!window.MWFX && (!document.querySelector('#settings') || !!document.querySelector('#ms-list .mi'))", timeout=20000)
                except Exception:
                    pass
                pg.wait_for_timeout(600)
                n0, same = -1, 0                                # the rows come in parts (status, rights): until the list stays the same
                for _ in range(30):
                    try:
                        n = len(pg.evaluate(ROWS_JS))
                    except Exception:
                        n = -2
                    same = same + 1 if n == n0 else 0; n0 = n
                    if same >= 3:
                        break
                    pg.wait_for_timeout(300)

            def shell(pg):
                try:
                    return pg.evaluate(SHELL_JS)
                except Exception:
                    return None

            def warte_hulle(pg, ms=4000):
                end = time.time() + ms / 1000.0; s = None
                while time.time() < end:
                    s = shell(pg)
                    if s and s["title"] and (not s["inner"] or "fenster=1" in s["inner"]):
                        pg.wait_for_timeout(350); s = shell(pg)
                        if s and s["cls"] == "fx-seite" and abs(s["rect"][1] - s["kopf"]) > 1:      # the head is just changing its height (0.2 s): measure again when it stands
                            pg.wait_for_timeout(600); s = shell(pg)
                        return s
                    pg.wait_for_timeout(150)
                return s

            def rahmen(pg):
                return next((f for f in pg.frames if f != pg.main_frame and "fenster=1" in f.url), None)

            def rahmen_zeilen(pg):
                """die Zeilen der Seite im Rahmen, erst wenn die Liste still steht (sie kommt in Teilen: Zustand, Rechte – wie laden());
                einmal gelesen kann eine Zeile gleich danach neu gebaut werden (CI rot 11.12.2026: Radio › ⚙ Einstellungen)"""
                k0, same, rows = None, 0, []
                for _ in range(30):
                    try:
                        fr_ = rahmen(pg)
                        rows = fr_.evaluate(ROWS_JS) if fr_ else []
                    except Exception:
                        rows = []
                    k = [x["key"] for x in rows]
                    same = same + 1 if k == k0 else 0; k0 = k
                    if same >= 3:
                        break
                    pg.wait_for_timeout(300)
                return rows

            def antippen(pg, get_doc, loc, key):
                """die Zeile mit diesem Schlüssel markieren und antippen. Wird sie dazwischen neu gebaut (die Markierung ist weg),
                noch einmal markieren - steht die markierte Zeile nach der Wartezeit noch da, ist sie wirklich nicht antippbar"""
                err = None
                for _v in range(3):
                    doc = get_doc()
                    try:
                        if doc is None or not doc.evaluate(MARK_JS, [key]):
                            return err or Exception("Zeile nicht mehr da")
                        loc.locator("[data-umt]").first.click(timeout=6000)
                        return None
                    except Exception as e:
                        err = e
                    try:
                        doc = get_doc()
                        if doc is not None and doc.evaluate("() => !!document.querySelector('[data-umt]')"):
                            return err                                  # still there and still not clickable: a real error
                    except Exception:
                        pass
                    pg.wait_for_timeout(300)
                return err

            def zu(pg):
                s = shell(pg)
                if not s:
                    return True
                try:
                    pg.locator(".fx-win:not(.fx-park) .fx-x").first.click(timeout=5000)
                except Exception:
                    return False
                for _ in range(30):
                    pg.wait_for_timeout(150)
                    if not shell(pg):
                        return True
                return False

            # ---- 1. die Listen-Seiten: Reiter + Unterreiter (aus der Seite gelesen) -------------------------------------------
            ctx, pg = kontext("full", {"width": 390, "height": 844})
            laden(pg, "/more")
            nav = pg.evaluate("() => [...document.querySelectorAll('header nav.nav a[href]')].map(a => new URL(a.href).pathname)")
            listen = []
            for tab in nav:
                if tab in REITER_OHNE:
                    continue
                laden(pg, tab)
                topt = pg.evaluate("() => { const a = document.querySelector('header nav.nav a.on'); return a ? new URL(a.href).pathname : ''; }")
                if tab not in listen:
                    listen.append(tab)
                for sub in pg.evaluate("() => [...document.querySelectorAll('header nav.subnav a[href]')].map(a => new URL(a.href).pathname)"):
                    if sub not in listen and sub not in nav:
                        listen.append(sub)
            ctx.close()
            print("Listen-Seiten (aus den Reitern gelesen): %s" % ", ".join(listen), flush=True)
            pruef(len(listen) >= 6, "mindestens 6 Listen-Seiten gefunden (%d)" % len(listen))

            def runde(modus, vp, stich=0, ebenen=True, name=""):
                ctx, pg = kontext(modus, vp)
                n_open = 0
                for L in listen:
                    laden(pg, L)
                    rows = pg.evaluate(ROWS_JS)
                    if stich:
                        rows = rows[:stich]
                    for r in rows:
                        if any(r["t"].startswith(k) for k in AUSNAHMEN):
                            inventar.setdefault("%s › %s" % (L, r["t"][:40]), "Ausnahme: " + next(v for k, v in AUSNAHMEN.items() if r["t"].startswith(k)))
                            continue
                        if r["blank"] or r["dl"]:
                            inventar.setdefault("%s › %s" % (L, r["t"][:40]), "neuer Reiter / Download (kein Untermenü)")
                            continue
                        wo = "%s %s › %s" % (name or modus, L, r["t"][:40])
                        if shell(pg):
                            zu(pg)
                        url0 = pg.url
                        if not pg.evaluate(MARK_JS, [r["key"]]):       # (by its key: the list may change after a window)
                            laden(pg, L)
                            if not pg.evaluate(MARK_JS, [r["key"]]):
                                inventar.setdefault("%s › %s" % (L, r["t"][:40]), "nicht mehr sichtbar (Liste geändert)"); continue
                        try:
                            pg.locator("[data-umt]").first.click(timeout=6000)
                        except Exception as e:
                            pruef(False, "%s: Zeile nicht antippbar (%s)" % (wo, str(e)[:80])); laden(pg, L); continue
                        s = warte_hulle(pg)
                        try:
                            pg.wait_for_load_state("domcontentloaded", timeout=8000)
                            path_now = pg.evaluate("() => location.pathname")
                        except Exception:
                            pg.wait_for_timeout(1500); path_now = pg.evaluate("() => location.pathname")
                        if path_now != L:
                            # a jump to another tab: there the shell must be open when the address names a sub-menu
                            pg.wait_for_timeout(1500); s = warte_hulle(pg, 6000)
                            if re.search(r"(#s=|setting=)", pg.url) and not s:
                                pruef(False, "%s: Sprung nach %s ohne Hülle" % (wo, pg.url.replace(base, "")))
                            elif s:
                                hulle_ok(s, modus, wo + " (Sprung %s)" % path_now)
                            inventar.setdefault("%s › %s" % (L, r["t"][:40]), "Sprung zu %s%s" % (path_now, " (dort in der Hülle)" if s else ""))
                            laden(pg, L); continue
                        ok = hulle_ok(s, modus, wo)
                        n_open += 1
                        inventar["%s › %s" % (L, r["t"][:40])] = "Hülle (%s): %s %s" % (s["id"] if s else "-", s["ic"] if s else "", s["title"] if s else "")
                        if a.bilder and modus == "full" and n_open in (1, 25):
                            pg.screenshot(path=os.path.join(a.bilder, "untermenue_%s_%d.png" % (modus, n_open)))
                        # ---- 2. inside: the rows of a page in the frame open as a level of the same shell -------------------------
                        if ok and ebenen and s and s["inner"]:
                            fl = pg.frame_locator(".fx-win:not(.fx-park) > iframe").first
                            inner_rows = rahmen_zeilen(pg)
                            for ir in inner_rows:
                                if ir["blank"] or ir["dl"] or any(ir["t"].startswith(k) for k in AUSNAHMEN):
                                    continue
                                wo2 = "%s › %s" % (wo, ir["t"][:36])
                                rahmen_zeilen(pg)                       # after the last level: the page in the frame settles again
                                e = antippen(pg, lambda: rahmen(pg), fl, ir["key"])
                                if e is not None:
                                    pruef(False, "%s: Zeile im Rahmen nicht antippbar (%s)" % (wo2, str(e)[:80])); break
                                for _w in range(40):              # a level opens or the main page leaves (a jump)
                                    pg.wait_for_timeout(150)
                                    try:
                                        if pg.evaluate("() => location.pathname") != L or (shell(pg) or {}).get("lv", 0) > 0:
                                            break
                                    except Exception:
                                        break
                                try:
                                    pg.wait_for_load_state("domcontentloaded", timeout=8000)
                                except Exception:
                                    pass
                                s2 = warte_hulle(pg)
                                if not s2 or s2["path"] != L:
                                    if s2 is None and pg.evaluate("() => location.pathname") != L:
                                        inventar.setdefault("%s › %s" % (wo.split(" ", 1)[1], ir["t"][:36]), "Sprung zu %s" % pg.url.replace(base, ""))
                                        laden(pg, L); break
                                if s2 and s2["lv"] == 0 and s2["title"] == s["title"] and s2["path"] == L and s2["id"] == s["id"]:
                                    pruef(False, "%s: öffnet nicht als Ebene der Hülle (Titel bleibt %r)" % (wo2, s2["title"])); break
                                if s2 and (s2["lv"] == 0 or s2["path"] != L):    # (a jump may lead into a fold: a page below the topic)
                                    # another window (e.g. a jump to another tab's sub-menu): it must be a shell too
                                    hulle_ok(s2, modus, wo2 + " (neue Hülle)")
                                    inventar.setdefault("%s › %s" % (wo.split(" ", 1)[1], ir["t"][:36]), "Hülle: %s %s" % (s2["ic"], s2["title"]))
                                    laden(pg, L); break
                                hulle_ok(s2, modus, wo2, vorher_titel=s["title"])
                                inventar["%s › %s" % (wo.split(" ", 1)[1], ir["t"][:36])] = "Ebene der Hülle: %s %s" % (s2["ic"] if s2 else "", s2["title"] if s2 else "")
                                try:
                                    pg.locator(".fx-win:not(.fx-park) .fx-x").first.click(timeout=5000)
                                except Exception:
                                    pass
                                pg.wait_for_timeout(900); s3 = warte_hulle(pg)
                                pruef(bool(s3) and s3["title"] == s["title"] and s3["lv"] == 0, "%s: × geht eine Ebene zurück (%s)" % (wo2, s3 and s3["title"]))
                                if not s3 or s3["title"] != s["title"]:
                                    break
                        closed = zu(pg)
                        pruef(closed, "%s: × schliesst die Hülle" % wo)
                        pruef(pg.evaluate("() => location.pathname") == L, "%s: nach × wieder auf %s" % (wo, L))
                        if not closed or pg.evaluate("() => location.pathname") != L:
                            laden(pg, L)
                    if L == "/tools" and not stich:
                        pass
                ctx.close()
                return n_open

            if a.runden in ("alle", "ganz"):
                n = runde("full", {"width": 390, "height": 844}, ebenen=True, name="Ganze Seite")
                print("Ganze Seite, Handy hoch: %d Untermenüs geöffnet (%.0f s)" % (n, time.time() - t0), flush=True)
                pruef(n >= 40, "Ganze Seite: mindestens 40 Untermenüs geprüft (%d)" % n)
                if not a.schnell:
                    n = runde("full", {"width": 844, "height": 390}, stich=1, ebenen=False, name="Ganze Seite quer")
                    n += runde("full", {"width": 1280, "height": 800}, stich=1, ebenen=False, name="Ganze Seite PC")
                    print("Stichproben Ganze Seite quer / PC: %d (%.0f s)" % (n, time.time() - t0), flush=True)
            if a.runden in ("alle", "unten") and not a.schnell:
                n = runde("bottom", {"width": 390, "height": 844}, ebenen=True, name="Von unten")
                print("Von unten, Handy hoch: %d (%.0f s)" % (n, time.time() - t0), flush=True)
                pruef(n >= 40, "Von unten: mindestens 40 Untermenüs geprüft (%d)" % n)
                n = runde("mid", {"width": 390, "height": 844}, stich=1, ebenen=False, name="Mitte")
                n += runde("side", {"width": 1280, "height": 800}, stich=1, ebenen=False, name="Von der Seite PC")
                print("Stichproben Mitte / Von der Seite PC: %d (%.0f s)" % (n, time.time() - t0), flush=True)
            pruef(not jsf, "keine JavaScript-Fehler (%s)" % jsf[:3])
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\nInventar (%d Untermenüs / Zeilen):" % len(inventar))
    for k in sorted(inventar):
        print("  %-60s %s" % (k[:60], inventar[k]))
    print("\n%d Prüfungen ok, %d Fehler (%.0f s)" % (len(OK), len(FEHLER), time.time() - t0))
    if FEHLER:
        print("FEHLER:\n  " + "\n  ".join(FEHLER[:80]))
        sys.exit(1)
    print("OK: alle Untermenüs wie Radio")


if __name__ == "__main__":
    main()
