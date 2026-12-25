#!/usr/bin/env python3
"""Rundgang: das gemeinsame Prüf-Skript vor «fertig» (Besitzer 13.12.2026, CLAUDE.md Regel 12).

Öffnet Seiten von MoveEye im Browser auf dem Handy (390 × 844) und dem iPad (820 × 1180 hoch, 1180 × 820 quer), direkt und in
der Hülle von MoveEye (MWFX.openFrame, wie aus «Mehr» geöffnet), liest den Inhalt und meldet von selbst nur die Funde:
  (a) ein Fenster (nach Antippen einer Karte) wiederholt nur den Text der Karte            -> Warnung
  (b) ein Bild / eine Überschrift, ohne Hülle sichtbar, in der Hülle im DOM, aber versteckt -> Fehler
  (c) seitliches Scrollen der Seite (überall) oder einer Reihe (iPad)                         -> Fehler
  (d) grosse leere Flächen auf dem iPad (schmale Spalte, leere Bänder)                        -> Warnung
  (e) kein oder mehr als ein sichtbares × in einer Ansicht (in der Hülle zählt ihr ×)         -> Fehler
  (f) JavaScript-Fehler                                                                       -> Fehler
  (g) Seite / Menü (offenes Fenster) auf dem Handy länger als 3 Bildschirmhöhen               -> «ZU LANG» (blockiert nicht,
      steht am Schluss als eigener Block; Claude meldet es dem Besitzer vor dem Release – Besitzer 15.12.2026); zu lang
      gemessen = nochmals messen, bis die Länge ruhig ist (Seiten, die sich nach dem Laden erst zusammenbauen, 17.12.2026)
Grenzwerte (grosszügig, mit Kommentar): werkzeuge/durchklicken_grenzen.json. Warnungen blockieren nicht (Exit 0), Fehler schon
(Exit 1). Bilder nur bei Funden: /tmp/durchklicken/ (für Helfer und Integrator – der Besitzer sieht sie nicht).

  python3 werkzeuge/durchklicken.py --seiten /info/,/radio        # nur diese Seiten (startet MoveEye im Testmodus)
  python3 werkzeuge/durchklicken.py                               # alle Seiten (Reiter, Unterreiter, Links in «Mehr» / Werkzeuge)
  python3 werkzeuge/durchklicken.py --html vorlage.html           # eine Vorlage von aussen (ohne MoveEye, ohne Hülle)
  weitere: --datei X.py (sonst die neueste webcam_bewegung_*.py) · --geraete handy,ipad,ipadquer · --ohne-huelle · --bilder ORDNER
           · --stil classic|apple|kacheln (Stil der Webseite; apple = «Liste»)
"""
import argparse
import base64
import functools
import glob
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Rundgang-" + base64.b16encode(os.urandom(5)).decode().lower()
GERAETE = {"handy": {"width": 390, "height": 844, "mobil": True},
           "ipad": {"width": 820, "height": 1180, "mobil": False},
           "ipadquer": {"width": 1180, "height": 820, "mobil": False}}
SKIP = re.compile(r"^/(tv|k|g|p|x|na|l|game|spiele/g|api|static|nt)/|\.(zip|pdf|jpg|png|json|csv|txt|mp4|mjpg)$|/stream|/video|logout")

# ---- the checks inside one document (JSON in, JSON out) -----------------------------------------------------------------
PRUEF_JS = r"""(G) => {
  const W = innerWidth, H = innerHeight, D = document.documentElement;
  const vis = e => { if (!e || !e.getClientRects().length) return false; const c = getComputedStyle(e);
    if (c.visibility === "hidden" || c.display === "none" || parseFloat(c.opacity) === 0) return false;
    const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const out = {W, H, seiteBreit: D.scrollWidth - W, reihen: [], xs: [], inhalt: [], breite: 0, baender: []};
  // (c) rows that scroll sideways (overflow-x auto / scroll and wider than they are)
  document.querySelectorAll("body *").forEach(e => { if (e.closest("svg")) return; const c = getComputedStyle(e);
    if (!/(auto|scroll)/.test(c.overflowX) || !vis(e)) return; const d = e.scrollWidth - e.clientWidth;
    if (d > G.reihe_breiter_px && e.clientWidth > 50) out.reihen.push({sel: name(e), mehr: d}); });
  // (e) visible close buttons in the upper part of the screen
  const xre = /^(×|✕|✖|✗|X)$/, lre = /schlie(ss|ß)en|close|fermer|chiudere|serrar/i;
  document.querySelectorAll("button, a, [role=button], span, div, i").forEach(e => { if (!vis(e)) return;
    const t = (e.textContent || "").trim(), l = (e.getAttribute("aria-label") || e.getAttribute("title") || "");
    if (!(xre.test(t) || (lre.test(l) && t.length <= 2))) return;
    if (e.querySelector("button, a, [role=button]")) return;                            // the innermost only
    if (G.x_nicht_zaehlen && e.matches(G.x_nicht_zaehlen)) return;                      // (closes a hint box, not the view)
    if (e.parentElement && e.parentElement.closest("button, a, [role=button]") && e.tagName !== "BUTTON" && e.tagName !== "A") return;
    const r = e.getBoundingClientRect();
    if (Math.max(r.width, r.height) < G.x_min_px || r.top > H * G.x_oben_anteil || r.bottom < 0) return;
    const hit = document.elementFromPoint(Math.min(W - 1, r.x + r.width / 2), Math.min(H - 1, Math.max(0, r.y + r.height / 2)));
    if (hit && !(hit === e || e.contains(hit) || hit.contains(e))) return;            // covered (e.g. by an open window)
    out.xs.push(name(e)); });
  // «‹ Zurück» / «‹ Mehr» at the top counts like an × where there is none (Kurzregel: «× oder ‹ Zurück»)
  // the head of MoveEye with its tabs is visible: there is a way out without × (like a tab page)
  out.appkopf = [...document.querySelectorAll("header nav.nav")].some(vis);
  out.zurueck = [...document.querySelectorAll("a, button")].filter(e => vis(e) && /^‹\s*\S/.test((e.textContent || "").trim())
    && e.getBoundingClientRect().top < H * G.x_oben_anteil).length;
  // (b) content: pictures and headings (for the comparison without / with the hull)
  const boxes = [];
  document.querySelectorAll("img, svg, h1, h2, h3, [role=heading], video, canvas").forEach(e => {
    if (e.closest("svg") && e.tagName.toLowerCase() !== "svg") return;
    const r = e.getBoundingClientRect(), v = vis(e);
    const isImg = /^(img|svg|video|canvas)$/i.test(e.tagName);
    if (isImg && v && (r.width < G.bild_min_px || r.height < G.bild_min_px)) return;
    const k = key(e); if (!k) return;
    out.inhalt.push({k, v, gewollt: !!(G.gewollt_versteckt && e.matches(G.gewollt_versteckt))}); });
  // (d) used width and empty bands (leaves with text or pictures in the page)
  const leaves = [];
  document.querySelectorAll("body *").forEach(e => { if (!vis(e) || e.closest("svg") && e.tagName.toLowerCase() !== "svg") return;
    const st = getComputedStyle(e); if (st.position === "fixed") return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim().length > 1);
    if (!(own || /^(IMG|svg|VIDEO|CANVAS|INPUT|SELECT|TEXTAREA|BUTTON)$/i.test(e.tagName))) return;
    const r = e.getBoundingClientRect(); leaves.push([r.left, r.top + scrollY, r.right, r.bottom + scrollY]); });
  if (leaves.length) {
    const l = Math.max(0, Math.min(...leaves.map(b => b[0]))), rr = Math.min(W, Math.max(...leaves.map(b => b[2])));
    out.breite = Math.max(0, rr - l) / W;
    leaves.sort((a, b) => a[1] - b[1]); let bottom = leaves[0][3];
    for (const b of leaves) { if (b[1] - bottom > H * G.leeres_band_max) out.baender.push(Math.round(b[1] - bottom)); bottom = Math.max(bottom, b[3]); }
  }
  // (g) length on the phone (owner 15.12.2026): an open window (fixed scroller over half the screen, e.g. a submenu #ms-page) counts
  //     instead of the page behind it; otherwise the page itself. In screen heights.
  let win = null;
  document.querySelectorAll("body *").forEach(e => { if (!vis(e)) return; const c = getComputedStyle(e);
    if (!/(auto|scroll)/.test(c.overflowY) || e.clientHeight < H * 0.5) return;
    let fx = false; for (let n = e; n; n = n.parentElement) if (getComputedStyle(n).position === "fixed") { fx = true; break; }
    if (fx && (!win || e.scrollHeight > win.scrollHeight)) win = e; });
  out.laenge = win ? {n: win.scrollHeight / H, wo: "Fenster " + name(win)} : {n: Math.max(D.scrollHeight, document.body ? document.body.scrollHeight : 0) / H, wo: "Seite"};
  out.text = (document.body ? document.body.innerText : "").replace(/\s+/g, " ").slice(0, 4000);
  return out;
  function name(e) { return (e.tagName.toLowerCase() + (e.id ? "#" + e.id : "") + (e.classList.length ? "." + [...e.classList].slice(0, 2).join(".") : "")).slice(0, 60); }
  function key(e) {
    const tg = e.tagName.toLowerCase();
    if (tg === "img") { const s = e.getAttribute("src") || ""; return s ? "img:" + (s.startsWith("data:") ? s.slice(0, 40) + "…" + s.length : s.split("?")[0].slice(-60)) + (e.id ? "#" + e.id : "") : ""; }
    if (/^(svg|video|canvas)$/.test(tg)) return e.id ? tg + "#" + e.id : "";          // only named ones (icons come and go)
    const t = (e.textContent || "").replace(/\s+/g, " ").trim().slice(0, 50); return t ? tg + ":" + t : "";
  }
}"""

# (a) cards: candidates on the page (the n-th is marked with data-rg for the click)
KARTEN_JS = r"""([sel, nie, n]) => { const re = new RegExp(nie, "i"), out = [];
  const vis = e => e.getClientRects().length && getComputedStyle(e).visibility !== "hidden";
  document.querySelectorAll("[data-rg]").forEach(e => e.removeAttribute("data-rg"));
  [...document.querySelectorAll(sel)].forEach(e => { if (!vis(e) || e.querySelector("input, select, textarea")) return;
    const a = e.closest("a[href]"); if (a && !/^#|^javascript:/i.test(a.getAttribute("href") || "")) return;
    const t = (e.innerText || "").replace(/\s+/g, " ").trim(); if (t.length < 3 || re.test(t)) return;
    if (out.length === n) e.setAttribute("data-rg", "1"); out.push(t.slice(0, 400)); });
  return out; }"""
# what covers most of the screen after the click (a window / sheet / dialog) - its text
OBEN_JS = r"""() => { const W = innerWidth, H = innerHeight, seen = new Set(), out = [];
  for (const [x, y] of [[.5, .45], [.5, .3], [.5, .65], [.3, .5], [.7, .5]]) {
    let e = document.elementFromPoint(W * x, H * y);
    while (e && e !== document.body) { const c = getComputedStyle(e), r = e.getBoundingClientRect();
      if ((c.position === "fixed" || e.tagName === "DIALOG") && r.width * r.height > W * H * 0.2) { if (!seen.has(e)) { seen.add(e); out.push((e.innerText || "").replace(/\s+/g, " ").trim()); } break; }
      e = e.parentElement; } }
  const f = document.querySelector(".fx-win:not(.fx-park)"); if (f && !seen.has(f)) out.push((f.innerText || "").replace(/\s+/g, " ").trim());
  return out.sort((a, b) => b.length - a.length)[0] || ""; }"""


def woerter(t):
    return [w for w in re.findall(r"[\wäöüéèàç]{3,}", (t or "").lower())]


class Rundgang:
    def __init__(self, grenzen, bilder):
        self.G = grenzen
        self.bilder = bilder
        self.funde = []                                        # (art, gerät, modus, seite, text)
        self.zu_lang = []                                      # (g): (seite, bildschirme, wo)
        self.gewollt_lang = []                                 # (g) long on purpose (laenge_ausnahmen): (seite, bildschirme)
        self.n_bild = 0
        self.ansichten = 0

    def fund(self, art, pg, geraet, modus, seite, text):
        bild = ""
        if self.bilder and pg is not None:
            self.n_bild += 1
            bild = os.path.join(self.bilder, "%03d_%s_%s_%s.jpg" % (self.n_bild, geraet, modus, re.sub(r"\W+", "_", seite).strip("_")[:40] or "start"))
            try:
                pg.screenshot(path=bild, type="jpeg", quality=70)
            except Exception:
                bild = ""
        self.funde.append((art, geraet, modus, seite, text, bild))
        print("%-7s %-8s %-6s %-28s %s" % (art, geraet, modus, seite[:28], text), flush=True)

    # -- (g) measured too long: measure again until the length stays the same (17.12.2026, /settings «5,8 Bildschirme» since 5.0.2:
    #    the page first shows the old cards and only ~0.5-1.5 s later (longer under load) the rows of the Mehr-Stil - 1,0 screens;
    #    the Rundgang measured 0.9 s after «load», sometimes in between). Stable = same length (±5 %) in 5 readings 0.4 s apart (1.6 s), max 8 s.
    def laenge_ruhig(self, doc, laenge):
        werte, t_end = [laenge], time.time() + self.G.get("laenge_warten_s", 8.0)
        while time.time() < t_end:
            time.sleep(0.4)
            try:
                werte.append(doc.evaluate(PRUEF_JS, self.G)["laenge"])
            except Exception:
                break
            l3 = [w["n"] for w in werte[-5:]]
            if len(l3) == 5 and max(l3) - min(l3) <= 0.05 * max(l3):
                break
        return werte[-1]

    # -- the checks of one view; doc = page or frame
    def pruefen(self, pg, doc, geraet, modus, seite, xs_huelle=None, reiter=False, vergleich=None):
        self.ansichten += 1
        G = self.G
        try:
            r = doc.evaluate(PRUEF_JS, G)
        except Exception as e:
            self.fund("FEHLER", pg, geraet, modus, seite, "Seite nicht lesbar (%s)" % str(e)[:100])
            return None
        if r["seiteBreit"] > G["seite_breiter_px"]:
            self.fund("FEHLER", pg, geraet, modus, seite, "(c) Seite scrollt seitlich (%d px breiter als der Bildschirm)" % r["seiteBreit"])
        if geraet.startswith("ipad") and r["reihen"]:
            self.fund("FEHLER", pg, geraet, modus, seite, "(c) Reihe scrollt seitlich: %s" % ", ".join(
                "%s (+%d px)" % (x["sel"], x["mehr"]) for x in r["reihen"][:3]))
        if geraet.startswith("ipad"):
            if r["breite"] and r["breite"] < G["breite_genutzt_min"]:
                self.fund("WARNUNG", pg, geraet, modus, seite, "(d) Inhalt nutzt nur %d %% der Breite" % round(r["breite"] * 100))
            if r["baender"]:
                self.fund("WARNUNG", pg, geraet, modus, seite, "(d) leeres Band %s px hoch" % ", ".join(map(str, r["baender"][:3])))
        if geraet == "handy" and modus == "direkt" and r.get("laenge") and r["laenge"]["n"] > G.get("laenge_max_bildschirme", 3.0):
            r["laenge"] = self.laenge_ruhig(doc, r["laenge"])
        aus_ = G.get("laenge_ausnahmen") or {}
        if geraet == "handy" and modus == "direkt" and r.get("laenge") and r["laenge"]["n"] > G.get("laenge_max_bildschirme", 3.0) \
                and (seite.rstrip("/") or "/") in {k.rstrip("/") or "/" for k in aus_ if not k.startswith("_")}:
            # (g) the owner wants this page long (durchklicken_grenzen.json «laenge_ausnahmen»): only a line, no finding
            if not any(x[0] == seite for x in self.gewollt_lang):
                self.gewollt_lang.append((seite, r["laenge"]["n"]))
        elif geraet == "handy" and modus == "direkt" and r.get("laenge") and r["laenge"]["n"] > G.get("laenge_max_bildschirme", 3.0):
            # (g) too long: no error (nothing is folded by itself) - Claude tells the owner before the release (owner 15.12.2026)
            self.fund("ZU LANG", pg, geraet, modus, seite, "ZU LANG: %s %s Bildschirme (%s, Grenze %s)" % (
                seite, ("%.1f" % r["laenge"]["n"]).replace(".", ","), r["laenge"]["wo"], ("%.1f" % G.get("laenge_max_bildschirme", 3.0)).replace(".", ",")))
            self.zu_lang.append((seite, r["laenge"]["n"], r["laenge"]["wo"]))
        xs = r["xs"] + (xs_huelle or [])
        if len(xs) > 1 or (not xs and not reiter and not r.get("zurueck") and not r.get("appkopf")):
            self.fund("FEHLER", pg, geraet, modus, seite, "(e) %d sichtbare × %s" % (len(xs), ", ".join(xs[:4])))
        if vergleich is not None:                             # (b) visible without the hull, hidden with it
            sichtbar_vorher = {x["k"] for x in vergleich if x["v"] and not x["gewollt"]}
            versteckt = sorted({x["k"] for x in r["inhalt"] if not x["v"] and not x["gewollt"] and x["k"] in sichtbar_vorher}
                               - {x["k"] for x in r["inhalt"] if x["v"]})
            if versteckt:
                self.fund("FEHLER", pg, geraet, modus, seite, "(b) in der Hülle versteckt, ohne Hülle sichtbar: %s" % "; ".join(v[:60] for v in versteckt[:4]))
        return r

    def karten(self, pg, geraet, modus, seite, doc=None):
        """(a) tap each card: does the window only repeat the text of the card?"""
        G, doc = self.G, doc or pg
        try:
            alle = doc.evaluate(KARTEN_JS, [G["karten_selektor"], G["nie_anklicken"], -1])
        except Exception:
            return
        for i, kt in enumerate(alle[:G["karten_pro_seite_max"]]):
            try:
                if not doc.evaluate(KARTEN_JS, [G["karten_selektor"], G["nie_anklicken"], i]):
                    continue
                url0 = pg.url
                doc.locator("[data-rg]").first.click(timeout=3000)
                pg.wait_for_timeout(600)
                fen = doc.evaluate(OBEN_JS)
                if not fen and doc is not pg:
                    fen = pg.evaluate(OBEN_JS)
                if fen and fen != kt:
                    fw, kw = woerter(fen), set(woerter(kt))
                    neu = [w for w in fw if w not in kw]
                    anteil = 1 - len(neu) / max(1, len(fw))
                    if fw and anteil >= G["fenster_gleich_anteil"] and len(set(neu)) <= G["fenster_neue_woerter_max"]:
                        self.fund("WARNUNG", pg, geraet, modus, seite, "(a) Fenster «%s» wiederholt nur den Kartentext (%d %% gleich)" % (kt[:40], round(anteil * 100)))
                pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
                if pg.url.split("#")[0] != url0.split("#")[0]:
                    return                                    # the card left the page: stop here (no deep tour)
                for sel in (".fx-win:not(.fx-park) .fx-x", "dialog[open] .x, .sh-x, .sheet.open .x"):
                    try:
                        if doc.locator(sel).first.is_visible():
                            doc.locator(sel).first.click(timeout=1500); pg.wait_for_timeout(250)
                    except Exception:
                        pass
            except Exception:
                continue


def starten(datei, tmp, port):
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False, "news_popup": False, "info_page": True, "detection_on": False}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    env = dict(os.environ, MOTIONWATCH_HOME=os.path.join(tmp, "home"), NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp, env=env)
    base = "http://127.0.0.1:%d" % port
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(240):
        if p.poll() is not None:
            sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-2000:])
        try:
            op.open(base + "/manifest.webmanifest", timeout=2); return p, base
        except Exception:
            time.sleep(1)
    p.kill(); sys.exit("MoveEye antwortet nicht")


def freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


def main():
    ap = argparse.ArgumentParser(description="Rundgang: Seiten auf Handy und iPad prüfen (Regel 12)")
    ap.add_argument("--datei", default="")
    ap.add_argument("--seiten", default="", help="Komma-Liste, z. B. /info/,/radio (leer = alle)")
    ap.add_argument("--html", default="", help="eine Vorlage von aussen prüfen (ohne MoveEye)")
    ap.add_argument("--geraete", default="handy,ipad,ipadquer")
    ap.add_argument("--ohne-huelle", action="store_true")
    ap.add_argument("--ohne-karten", action="store_true", help="(a) auslassen (schneller)")
    ap.add_argument("--bilder", default="/tmp/durchklicken")
    ap.add_argument("--stil", default="", choices=["", "classic", "apple", "kacheln"], help="Stil der Webseite (Teil 639zzzzzzzzzzzzzv: classic | apple = «Liste» | kacheln; leer = ab Werk)")
    ap.add_argument("--grenzen", default=os.path.join(HIER, "durchklicken_grenzen.json"))
    a = ap.parse_args()
    G = {k: v for k, v in json.load(open(a.grenzen, encoding="utf-8")).items() if not k.startswith("_")}
    if a.bilder:
        shutil.rmtree(a.bilder, ignore_errors=True); os.makedirs(a.bilder, exist_ok=True)
    geraete = [g for g in a.geraete.split(",") if g in GERAETE]
    rg = Rundgang(G, a.bilder)
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix="mw_rundgang_")
    proc, srv = None, None
    ign = re.compile(G["konsole_ignorieren"], re.I)
    try:
        if a.html:
            d = os.path.dirname(os.path.abspath(a.html))
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Still, directory=d))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base, seiten, reiter = "http://127.0.0.1:%d" % srv.server_address[1], ["/" + os.path.basename(a.html)], set()
            a.ohne_huelle, auth = True, None
        else:
            datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                                                                 key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
            print("Rundgang mit %s" % os.path.basename(datei), flush=True)
            proc, base = starten(datei, tmp, freier_port())
            auth = {"username": "admin", "password": PASSWORT}
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(g):
                v = GERAETE[g]
                ctx = br.new_context(viewport={"width": v["width"], "height": v["height"]}, is_mobile=v["mobil"], has_touch=True,
                                     http_credentials=auth, locale="de-CH", color_scheme="dark")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                    + ("localStorage.setItem('mw-stil','%s');" % a.stil if a.stil else "") +
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}"
                                    "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                                    "s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt,[class*=g2-tt]{display:none!important}';document.head.appendChild(s);});")
                pg = ctx.new_page(); pg.set_default_timeout(15000)
                fehler = []
                pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))
                pg.on("console", lambda m: fehler.append(m.text[:200]) if m.type == "error" and not ign.search(m.text)
                      and not m.text.startswith("Failed to load resource") else None)
                # (a failed request: with its address - the console only says «Failed to load resource»)
                pg.on("response", lambda r: fehler.append("HTTP %d %s" % (r.status, r.url.split("//", 1)[-1].split("/", 1)[-1][:80]))
                      if r.status >= 400 and r.status not in G["http_ignorieren"] and not ign.search(r.url) else None)
                pg.on("dialog", lambda dlg: dlg.dismiss())
                return ctx, pg, fehler

            def laden(pg, pfad):
                try:
                    pg.goto(base + pfad, wait_until="domcontentloaded", timeout=20000)
                    pg.wait_for_load_state("load", timeout=8000)
                except Exception:
                    pass
                pg.wait_for_timeout(900)
                if "open=" in pfad:                           # a submenu opened by the address (/settings?open=grp:…): wait for its window
                    try:
                        pg.wait_for_function("() => document.body && document.body.classList.contains('fx-open')", timeout=6000)
                        pg.wait_for_timeout(1200)
                    except Exception:
                        pass

            if not a.html:
                ctx, pg, _f = kontext("handy")
                laden(pg, "/more")
                reiter = set(pg.evaluate("() => [...document.querySelectorAll('header nav.nav a[href]')].map(a => new URL(a.href).pathname)"))
                for t in sorted(reiter):                      # the sub-tabs (Mehr: Übersicht / Spielen / Anleitung / Werkzeuge …) are tabs too
                    laden(pg, t)
                    reiter |= set(pg.evaluate("() => [...document.querySelectorAll('header nav.subnav a[href]')].map(a => new URL(a.href).pathname)"))
                if a.seiten:
                    seiten = [s.strip() for s in a.seiten.split(",") if s.strip()]
                else:
                    seiten = []
                    for start in ["/more"] + sorted(reiter):
                        laden(pg, start)
                        for h in pg.evaluate("""() => [...document.querySelectorAll('header nav.subnav a[href], main a[href]')]
                                .filter(a => !a.hasAttribute('download')).map(a => new URL(a.href, location.href))
                                .filter(u => u.origin === location.origin).map(u => u.pathname)"""):
                            if not SKIP.search(h) and h not in seiten:
                                seiten.append(h)
                    for s in sorted(reiter) + ["/info/"]:
                        if s not in seiten:
                            seiten.append(s)
                ctx.close()
                print("%d Seiten: %s" % (len(seiten), " ".join(seiten)), flush=True)

            for g in geraete:
                ctx, pg, fehler = kontext(g)
                for s in seiten:
                    fehler.clear()
                    laden(pg, s)
                    direkt = rg.pruefen(pg, pg, g, "direkt", s, reiter=s in reiter)
                    if not a.ohne_karten:
                        rg.karten(pg, g, "direkt", s)
                    if fehler:
                        rg.fund("FEHLER", pg, g, "direkt", s, "(f) JS-Fehler: %s" % " | ".join(dict.fromkeys(fehler))[:300])
                    if a.ohne_huelle or s in reiter or direkt is None:
                        continue
                    # in the hull: as opened from «Mehr»
                    fehler.clear()
                    laden(pg, "/more")
                    try:
                        pg.wait_for_function("() => !!window.MWFX && !!MWFX.openFrame", timeout=10000)
                        pg.evaluate("(s) => MWFX.openFrame(s)", s)
                        pg.wait_for_selector(".fx-win.fx-ok:not(.fx-park) iframe", timeout=12000)
                        pg.wait_for_timeout(1200)
                        fr = next((f for f in pg.frames if f != pg.main_frame and "fenster=1" in f.url), None)
                    except Exception as e:
                        fr = None
                    if fr is None:
                        if pg.url.split("#")[0].endswith(s) or s.rstrip("/") in pg.url:
                            continue                          # (opens as its own page, not in the hull - like a tab)
                        rg.fund("WARNUNG", pg, g, "Hülle", s, "öffnet nicht in der Hülle (kein Rahmen)")
                        continue
                    xs_h = pg.evaluate("""() => [...document.querySelectorAll('.fx-win:not(.fx-park) .fx-x')].filter(x => x.getClientRects().length
                                          && getComputedStyle(x).visibility !== 'hidden').map(() => 'Hülle .fx-x')""")
                    rg.pruefen(pg, fr, g, "Hülle", s, xs_huelle=xs_h, vergleich=direkt["inhalt"])
                    if not a.ohne_karten:
                        rg.karten(pg, g, "Hülle", s, doc=fr)
                    if fehler:
                        rg.fund("FEHLER", pg, g, "Hülle", s, "(f) JS-Fehler: %s" % " | ".join(dict.fromkeys(fehler))[:300])
                ctx.close()
            br.close()
    finally:
        if proc:
            proc.terminate()
            try:
                proc.wait(10)
            except Exception:
                proc.kill()
        if srv:
            srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    nf = sum(1 for f in rg.funde if f[0] == "FEHLER")
    nw = sum(1 for f in rg.funde if f[0] == "WARNUNG")
    if rg.zu_lang:                                            # (g) a block of its own at the end: Claude reports it to the owner before the release
        print("\nZU LANG (Handy 390 px, über %s Bildschirme) – vor dem Release dem Besitzer melden, mit Vorschlag zum Einklappen:" % (
            ("%.1f" % G.get("laenge_max_bildschirme", 3.0)).replace(".", ",")))
        for s_, n_, wo in sorted(rg.zu_lang, key=lambda x: -x[1]):
            print("  ZU LANG: %s %s Bildschirme (%s)" % (s_, ("%.1f" % n_).replace(".", ","), wo))
    for s_, n_ in getattr(rg, "gewollt_lang", []):            # (g) long on purpose (owner) - shown, not counted
        print("  lang, vom Besitzer so gewollt: %s %s Bildschirme (durchklicken_grenzen.json «laenge_ausnahmen»)" % (s_, ("%.1f" % n_).replace(".", ",")))
    print("\nRundgang: %d Ansichten, %d Fehler, %d Warnungen, %d zu lang, %.0f s%s" % (rg.ansichten, nf, nw, len(rg.zu_lang), time.time() - t0,
          (" – Bilder: %s" % a.bilder) if rg.funde and a.bilder else ""))
    return 1 if nf else 0


class _Still(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if __name__ == "__main__":
    sys.exit(main())
