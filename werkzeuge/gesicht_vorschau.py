#!/usr/bin/env python3
"""Vorschau «Claude als Gesicht» (Teile 639zzzzk_claude_zz_gesicht + 639zzzzk_claude_zzzzzz_roboter) – ohne MoveEye, ohne Playwright.

Nimmt das JavaScript direkt aus quelle/ (MWFACE, MWROBO), baut kleine HTML-Seiten mit Ersatz für den Chat (MWCCX, MWVoice) und
macht mit Chromium headless Bildschirmfotos und Messungen:

  - gesichter.png: alle Gefühle nebeneinander (ruhig gestellt) + «spricht» (Equalizer)
  - anordnung_<B>x<H>[_ohne].png: Roboter-Gespräch mit Bild (Anordnung C) bzw. ohne Bild, Handy hoch 390 × 844, quer 844 × 390, PC 1280 × 800
  - Messungen (Kopfbreite, Lage der Sprechblase, waagrechter Überlauf) aus --dump-dom

  python3 werkzeuge/gesicht_vorschau.py [--bilder ORDNER] [--chromium PFAD]
Exit 1, wenn eine Messung nicht stimmt (Kopf ~30 % links oben, Blase daneben, Inhalt darunter, kein Überlauf, alle Gefühle verschieden).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(bed, text):
    print(("  ok   " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def literal(datei, name):
    s = open(os.path.join(REPO, "quelle", datei), encoding="utf-8").read()
    return re.search(name + r' = r"""(.*?)"""', s, re.S).group(1)


KOPF = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>:root{--bg:#0f1420;--panel:#182030;--line:#2a3448;--txt:#e8eef8;--mut:#9aa8c0;--acc:#4f8cff;--red:#e5484d;--blu:#4f8cff}
html,body{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,sans-serif}main{padding:8px 12px 120px;max-width:1200px;margin:0 auto}
button.sec{background:var(--panel);color:var(--txt);border:1px solid var(--line)}
.gal{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;padding:8px}.gal figure{margin:0;text-align:center;font-size:13px;color:var(--mut)}
.gal svg{width:100%;height:auto}.gal svg .tx{fill:#5fd0ff;font-weight:700;font-family:system-ui,sans-serif}
.cc-in{position:fixed;left:0;right:0;bottom:0;height:96px;background:#141b29;border-top:1px solid var(--line)}
#res{display:none}</style></head><body>"""

# the chat as far as MWFACE / MWROBO need it: #cc-chat with one answer, MWCCX (pictures / cards), MWVoice (speech)
ERSATZ = r"""<script>
window.__out = s => { document.getElementById("res").textContent = s; try { parent.postMessage(s, "*"); } catch (e) {} };
window.__err = []; addEventListener("error", e => { __err.push(String(e.message) + " @" + e.lineno); __out(JSON.stringify({err: __err})); });
const __ce = console.error; console.error = function () { __err.push("console: " + [...arguments].map(String).join(" ")); return __ce.apply(console, arguments); };
try { localStorage.setItem("mw-cc-face", "1"); localStorage.setItem("mw-cc-face-sub", "1"); } catch (e) {}
window.MWVoice = {play: () => Promise.resolve(), speak: () => new Promise(r => setTimeout(r, 60000))};
const PIC = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90"><rect width="160" height="90" fill="#2c7fb8"/><rect y="55" width="160" height="35" fill="#3f8f4f"/><circle cx="125" cy="22" r="11" fill="#ffd23f"/><path d="M0 55 L40 25 L70 55 Z" fill="#6b7a8f"/><path d="M50 55 L95 15 L140 55 Z" fill="#7d8ca1"/></svg>');
window.MWCCX = {acts: function () {}, mark: function () {},
  show: a => { const d = document.createElement("div"); d.className = "ccx ccx-show";
               d.innerHTML = '<div class="ccx-one"><img alt="See" src="' + PIC + '" style="display:block;width:100%;border-radius:12px"></div><p style="margin:4px 0;color:var(--mut)">See.jpg · Ferien</p>'; return d; },
  card: a => { const d = document.createElement("div"); d.className = "ccq"; d.textContent = "Karte"; return d; }};
</script>"""


def seite_gesichter(face):
    return (KOPF + '<main><div class="cc-chat" id="cc-chat"></div></main><div class="gal" id="gal"></div><pre id="res"></pre>' + ERSATZ +
            "<script>" + face + "</script><script>" + r"""
addEventListener("load", function () {
  const F = window.MWFACE; if (!F.on()) F.toggle();
  const g = document.getElementById("gal"), res = {moods: {}, n: 0};
  const snap = (i, name) => { const sv = document.getElementById("mf-svg").outerHTML.replace(/mf-/g, "g" + i + "-");
    const f = document.createElement("figure"); f.innerHTML = sv + "<figcaption>" + name + "</figcaption>"; g.appendChild(f); return sv; };
  F.test({still: true});
  F.moods.forEach((m, i) => { F.show(m); F.test({still: true}); res.moods[m] = document.getElementById("mf-face").innerHTML.length; snap(i, m);
                              res[m] = document.getElementById("mf-face").innerHTML; });
  res.n = new Set(F.moods.map(m => res[m])).size; F.moods.forEach(m => delete res[m]);
  F.show("calm"); F.test({still: false}); window.MWVoice.speak("Hallo");
  const tk = setInterval(() => F.test({}), 40);                   // frames by hand (headless: few animation frames)
  setTimeout(() => { clearInterval(tk); const i = F.info(); res.speak = {eq: i.eq, side: i.side, ant: i.ant, st: i.st};
    snap(99, "spricht (Equalizer)"); document.getElementById("cc-face").hidden = true; document.querySelector("main").style.display = "none";
    res.err = window.__err; __out(JSON.stringify(res)); }, 1500);
});
</script></body></html>""")


def seite_anordnung(face, robo, mit_x):
    return (KOPF + '<main><div class="cc-chat" id="cc-chat"><div class="cc-ai"><div class="cc-md">Hier ist das Foto vom See.</div></div></div></main>'
            # headless Chromium with virtual time does not run CSS transitions / animations to the end: the final state only
            '<style>#cc-face .mf-btn,#cc-face *{transition:none!important;animation:none!important}</style>'
            '<div class="cc-in"></div><pre id="res"></pre>' + ERSATZ + "<script>" + face + "</script><script>" + robo + "</script><script>" + r"""
addEventListener("load", function () {
  const F = window.MWFACE, X = window.MWCCX; if (!F.on()) F.toggle();
  F.job({id: "j1", text: "Hier ist das Foto vom See bei den Ferien, aufgenommen am Morgen.", state: "done", face: "happy"});
  if (MIT_X) X.acts({it: document.querySelector("#cc-chat .cc-ai")}, [{k: "show", items: [{}]}]);
  setTimeout(() => {
    const r = e => { const b = document.querySelector(e); if (!b || b.hidden) return null; const q = b.getBoundingClientRect(); return {x: Math.round(q.left), y: Math.round(q.top), w: Math.round(q.width), h: Math.round(q.height)}; };
    __out(JSON.stringify({vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, cls: document.getElementById("cc-face").className,
      head: r("#mf-btn"), sub: r("#mf-sub"), x: r("#mf-x"), mic: r("#mf-mic"), info: window.MWROBO.info ? window.MWROBO.info() : null, mood: F.info().mood, err: window.__err}));
  }, 1200);
});
</script></body></html>""".replace("MIT_X", "true" if mit_x else "false"))


def chromium(exe, html, png, w, h, tmp):
    """the page in an iframe of exactly w × h (headless Chromium windows are at least 500 px wide); the iframe's #res is copied out"""
    outer = ('<!doctype html><html><body style="margin:0;background:#0f1420"><pre id="res" style="display:none"></pre><script>addEventListener("message", '
             'e => { document.getElementById("res").textContent = String(e.data); });</script>'
             '<iframe id="f" src="i.html" style="border:0;width:%dpx;height:%dpx;display:block"></iframe></body></html>' % (w, h))
    p = os.path.join(tmp, "s.html")
    open(p, "w", encoding="utf-8").write(outer)
    open(os.path.join(tmp, "i.html"), "w", encoding="utf-8").write(html)
    base = [exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--user-data-dir=" + os.path.join(tmp, "prof"),
            "--force-device-scale-factor=2", "--window-size=%d,%d" % (max(w, 500), h), "--virtual-time-budget=6000"]
    out = {}
    try:
        r = subprocess.run(base + ["--dump-dom", "file://" + p], capture_output=True, text=True, timeout=180)
        m = re.search(r'<pre id="res"[^>]*>(.*?)</pre>', r.stdout, re.S)
        if not (m and m.group(1).strip()):
            print("  Chromium ohne Ergebnis: %s | %s" % (r.stdout[-300:].replace("\n", " "), r.stderr[-300:].replace("\n", " ")))
        else:
            out = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        if png:
            subprocess.run(base + ["--screenshot=" + png, "file://" + p], capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        print("  Chromium: Zeit abgelaufen")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "gesicht_vorschau"))
    ap.add_argument("--chromium", default=shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome") or "")
    a = ap.parse_args()
    if not a.chromium:
        print("Chromium fehlt – keine Vorschau")
        return 1
    os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_gv_")
    face = literal("639zzzzk_claude_zz_gesicht.py", "CLAUDE_FACE_JS")
    robo = literal("639zzzzk_claude_zzzzzz_roboter.py", "CLAUDE_ROBO_JS")
    try:
        r = chromium(a.chromium, seite_gesichter(face), os.path.join(a.bilder, "gesichter.png"), 900, 1100, tmp)
        ok(not r.get("err"), "keine JS-Fehler %s" % r.get("err"))
        n = len(r.get("moods") or {})
        ok(n == 19 and r.get("n") == n, "Gefühle gezeichnet und alle verschieden (%s von %d)" % (r.get("n"), n))
        sp = r.get("speak") or {}
        ok(sp.get("eq", 0) > .9 and sp.get("side") == "#5fd0ff" and sp.get("ant") == "#4ade80" and sp.get("st") == "talk",
           "spricht: Equalizer, Seitenlichter hell, Antenne grün (%s)" % sp)
        for (w, h) in ((390, 844), (844, 390), (1280, 800)):
            for mit in (True, False):
                name = "anordnung_%dx%d%s.png" % (w, h, "" if mit else "_ohne")
                m = chromium(a.chromium, seite_anordnung(face, robo, mit), os.path.join(a.bilder, name), w, h, tmp)
                hd, sb, bx = m.get("head") or {}, m.get("sub") or {}, m.get("x") or {}
                ok(not m.get("err"), "%s: keine JS-Fehler %s" % (name, m.get("err")))
                ok(bool(m) and m.get("sw", 9999) <= w, "%s: kein waagrechter Überlauf (%s)" % (name, m.get("sw")))
                if not mit and w >= h:                                     # ab 4.61.1 Anordnung C immer: quer / PC Kopf links
                    ok("mf-has-x" not in m.get("cls", "") and hd.get("x", 999) + hd.get("w", 0) <= w * .45, "%s: ohne Bild Kopf links (%s)" % (name, hd))
                elif w < h:
                    ok(("mf-has-x" in m.get("cls", "")) == mit and .22 * w <= hd.get("w", 0) <= .34 * w and hd.get("x", 99) < 30,
                       "%s: Kopf klein links oben (%s)" % (name, hd))
                    ok(sb.get("x", 0) >= hd.get("x", 0) + hd.get("w", 0) and sb.get("y", 999) < hd.get("y", 0) + hd.get("h", 0),
                       "%s: Sprechblase neben dem Kopf (%s)" % (name, sb))
                    ok(not mit or bx.get("y", 0) >= hd.get("y", 0) + hd.get("h", 0) - 2 and bx.get("w", 0) >= w * .85, "%s: Inhalt darunter, volle Breite (%s)" % (name, bx))
                else:
                    ok("mf-has-x" in m.get("cls", "") and bx.get("x", 0) > hd.get("x", 0) + hd.get("w", 0), "%s: Kopf links, Inhalt rechts (%s | %s)" % (name, hd, bx))
        print("Bilder: " + a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Gesicht-Vorschau: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
