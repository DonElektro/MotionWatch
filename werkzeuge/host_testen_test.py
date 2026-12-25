#!/usr/bin/env python3
"""Seite «Testen» auf der Homepage (Teil 639zzzzw_host_testen): Simulator und MoveEye in einem Fenster, im Browser durchgeklickt.

MoveEye im Host-Modus hinter einem nachgebauten Webspace (host_demo_test.Proxy schneidet /demo ab); /Sim/ ist ein kleiner Ersatz, der
sich wie der Browser-Simulator meldet (MWTUN2). Handy hoch und quer, iPad, PC:
  startet mit «Geteilt», alle drei Ansichten, Trennlinie, Handy verschieben / vergrössern / wegklappen, Tauschen; Rahmen werden dabei nie
  neu geladen; nichts ragt hinaus; × zur Homepage; Simulator verbindet sich, erster Schritt; zweiter Besucher: «Besetzt», Warten,
  Nicht warten, nur Simulator; Webspace sperrt das Einbetten: Hinweis mit zwei Fenstern; /Sim/ in der Sandbox geht; zu wenig Speicher.
python3 werkzeuge/host_testen_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER] [--sim ORDNER mit dem echten Browser-Simulator]
"""
import argparse, glob, os, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "werkzeuge"))
import host_demo_test as H  # noqa: E402

FAIL = []
SIM = b"""<!doctype html><meta charset=utf-8><title>Sim</title><style>html,body{margin:0;height:100%;background:#28613c;color:#fff;font:20px sans-serif}</style>
<p id=p>Simulator</p><script>var w=new WebSocket(location.origin.replace("http","ws")+"/demo/simtun"),p=document.getElementById("p");
if(new URLSearchParams(location.search).get("moveeye")==="aus")w.close();
w.onopen=function(){w.send("MWTUN2 demo x"+Math.random())};w.onmessage=function(e){if(typeof e.data!=="string")return;var t=e.data.trim();
if(t==="PING")w.send("PONG");if(t==="OK"||t==="TAKEN")p.textContent=t;if(t.indexOf("OPEN")===0)w.send("CLOSE "+t.split(" ")[1]);};</script>"""
TYP = {"html": "text/html; charset=utf-8", "js": "text/javascript", "wasm": "application/wasm", "png": "image/png"}


def ok(c, what):
    print(("  ok  " if c else "  FEHLER  ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


class Webspace(H.Proxy):
    kopf = ""; ordner = ""

    def one(self, c):
        try:
            c.settimeout(60)
            h = c.recv(65536, socket.MSG_PEEK)
            path = h.split(b" ", 2)[1].decode("latin-1").split("?")[0]
        except (OSError, IndexError):
            c.close(); return
        c.settimeout(None)
        if path != "/" and not path.startswith("/Sim/"):
            return super().one(c)
        try:
            c.recv(65536)
            n = path[5:] or "index.html"
            if path == "/":
                d, t, k = b"<!doctype html><title>Homepage</title><h1>Homepage</h1>", TYP["html"], ""
            elif self.ordner:
                f = os.path.join(self.ordner, os.path.basename(n))
                d, t, k = (open(f, "rb").read() if os.path.isfile(f) else b""), TYP.get(n.rsplit(".", 1)[-1], "application/octet-stream"), self.kopf
            else:
                d, t, k = SIM, TYP["html"], self.kopf
            c.sendall(("HTTP/1.1 200 OK\r\nContent-Type: %s\r\nAccess-Control-Allow-Origin: *\r\n%sContent-Length: %d\r\nConnection: close\r\n\r\n" % (t, k, len(d))).encode()
                      + (b"" if h.startswith(b"HEAD") else d))
        except OSError:
            pass
        finally:
            c.close()


LAGE = """() => { const r = i => { const e = document.getElementById(i), b = e.getBoundingClientRect(); return e.hidden ? null : [b.left, b.top, b.width, b.height].map(Math.round); };
 const s = document.getElementById('stage').getBoundingClientRect(); return {sim: r('ps'), me: r('pm'), split: r('split'), grip: r('grip'), size: r('size'), pill: r('pill'), swap: r('swap'),
 stage: [s.left, s.top, s.width, s.height].map(Math.round), sw: document.documentElement.scrollWidth, W: innerWidth, view: (document.querySelector('#seg [aria-pressed=true]') || {}).dataset?.v,
 seg: [...document.querySelectorAll('#seg button')].every(b => b.scrollWidth <= b.clientWidth + 1 && b.getBoundingClientRect().right <= innerWidth), x: document.getElementById('mw-back').getBoundingClientRect().right <= innerWidth}; }"""
OBEN = """([o, z]) => { const s = document.getElementById('stage').getBoundingClientRect(), f = document.getElementById(o); let n = 0, m = 0;
 for (let x = .15; x < 1; x += .175) for (let y = .15; y < 1; y += .175) { m++; const e = document.elementFromPoint(s.left + s.width * x, s.top + s.height * y); if (e && (e.id === o || f.contains(e))) n++; } return n === m; }"""
KARTE = "() => { const c = document.getElementById('card'); return c.hidden ? null : [c.querySelector('h2').textContent, ...[...c.querySelectorAll('nav button')].map(b => b.textContent)]; }"


def ansichten(pg, name, bilder):
    pg.evaluate("() => { window.__n = 0; for (const i of ['sim', 'me']) document.getElementById(i).addEventListener('load', () => window.__n++); }")
    lage = lambda: pg.evaluate(LAGE)

    def bild(n):
        if bilder:
            pg.screenshot(path=os.path.join(bilder, f"{name}_{n}.png"))

    def zug(sel, dx, dy):
        b = pg.locator(sel).bounding_box(); x, y = b["x"] + min(20, b["width"] / 2), b["y"] + b["height"] / 2
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + dx / 2, y + dy / 2); pg.mouse.move(x + dx, y + dy); pg.mouse.up()
    a = lage(); quer = a["stage"][2] >= a["stage"][3]; bild("1_geteilt")
    ok(a["view"] == "split" and a["split"] and (a["sim"][0] < a["me"][0] if quer else a["sim"][1] < a["me"][1]),
       f"{name}: startet mit «Geteilt» ({'nebeneinander' if quer else 'oben Simulator, unten MoveEye'})")
    ok(a["sw"] <= a["W"] and a["seg"] and a["x"], f"{name}: nichts ragt hinaus, Leiste ganz lesbar")
    zug("#split", 70 if quer else 0, 0 if quer else 70); b = lage()
    ok(abs((b["sim"][2] - a["sim"][2]) if quer else (b["sim"][3] - a["sim"][3])) in range(55, 86), f"{name}: Trennlinie verschoben")
    st = b["stage"]; lang = st[2] if quer else st[3]
    for wer, weg, taste in (("sim", -1, "Home"), ("me", 1, "End")):              # Fenster ganz zu (Besitzer 24.12.2026, 18:34)
        offen, zu, k = ("me" if wer == "sim" else "sim"), {"sim": "ps", "me": "pm"}[wer], 0 if quer else 1
        zug("#split", *((weg * lang, 0) if quer else (0, weg * lang))); c = lage(); bild("5_nur_" + offen)
        g = c["split"]
        ok(c[offen][2 + k] >= lang - 24 and c[offen][3 - k] == st[3 - k] and pg.evaluate(OBEN, [{"sim": "ps", "me": "pm"}[offen], zu]), f"{name}: Griff rastet am Rand ein, nur {offen} zu sehen")
        ok(abs(g[k] - st[k]) <= 1 if weg < 0 else abs(g[k] + g[2 + k] - st[k] - lang) <= 1, f"{name}: Griff bleibt am Rand")
        ok(c[wer][2] > 60 and c[wer][3] > 60 and pg.evaluate("i => document.getElementById(i).inert && getComputedStyle(document.getElementById(i)).display !== 'none'", zu),
           f"{name}: {wer} behält seine Grösse {c[wer][2:]} (läuft weiter), nicht bedienbar")
        x, y = g[0] + g[2] / 2, g[1] + g[3] / 2
        pg.mouse.click(x + (12 * -weg if quer else 0), y + (0 if quer else 12 * -weg)); c = lage()
        ok(abs(c["sim"][2 + k] - c["me"][2 + k]) <= 2 and not pg.evaluate("() => ['ps', 'pm'].some(i => document.getElementById(i).inert)"), f"{name}: Tippen neben den Griff (Finger) öffnet «Geteilt»")
        pg.focus("#split"); pg.keyboard.press(taste); ok(pg.evaluate("i => document.getElementById(i).inert", zu), f"{name}: Taste {taste} schliesst {wer}")
        zug("#split", *((-weg * lang * .5, 0) if quer else (0, -weg * lang * .5))); c = lage()
        ok(abs(c["sim"][2 + k] / lang - .5) < .12, f"{name}: Ziehen öffnet wieder")
    pg.click("[data-v=phone]"); a = lage(); bild("2_handy")
    st = a["stage"]
    innen = lambda r: r[0] >= st[0] and r[1] >= st[1] and r[0] + r[2] <= st[0] + st[2] + 1 and r[1] + r[3] <= st[1] + st[3] + 1
    ok(a["sim"][2:] == st[2:] and innen(a["me"]) and innen(a["grip"]) and a["me"][2] < st[2] * .7, f"{name}: Handy im Bild, Simulator gross")
    zug("#grip", -60, -10); b = lage()
    ok(b["me"][0] < a["me"][0] - 40 and innen(b["me"]), f"{name}: Handy verschoben")
    zug("#size", -40, -40); d = lage()
    ok(d["me"][2] < b["me"][2] - 12 and abs(d["me"][3] / d["me"][2] - b["me"][3] / b["me"][2]) < .05, f"{name}: Handy kleiner, gleiche Form")
    pg.click("#fold"); e = lage()
    ok(e["pill"] and not e["grip"], f"{name}: Handy weggeklappt"); pg.click("#pill"); ok(lage()["grip"], f"{name}: Handy wieder da")
    pg.click("[data-v=small]"); a = lage(); bild("3_klein")
    ok(a["me"][2:] == st[2:] and a["sim"][2] < st[2] * .6 and innen(a["sim"]), f"{name}: Klein, MoveEye gross")
    pg.click("#swap"); b = lage(); bild("4_getauscht")
    ok(b["sim"][2:] == st[2:] and b["me"][2] < st[2] * .6 and innen(b["me"]), f"{name}: Antippen tauscht")
    zug("#swap", -30, -40); c = lage()
    ok(c["sim"][2:] == st[2:] and c["me"][0] < b["me"][0] - 20 and c["me"][1] < b["me"][1] - 30 and innen(c["me"]), f"{name}: kleines Bild verschoben (tauscht dabei nicht)")
    ok(pg.evaluate("() => document.querySelectorAll('[id=mw-back]').length") == 1, f"{name}: nur ein Knopf zum Schliessen")
    pg.click("#swap"); pg.click("[data-v=split]")
    ok(pg.evaluate("() => window.__n") == 0, f"{name}: Rahmen nie neu geladen")


def warte(pg, js, s=20):
    t = time.time()
    while time.time() - t < s:
        if pg.evaluate(js):
            return True
        pg.wait_for_timeout(200)
    return False


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--sim", default="")
    ar = ap.parse_args()
    mw = os.path.abspath(ar.datei) if ar.datei else sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*_*_*.py")),
                                                         key=lambda p: tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]))[-1]
    from playwright.sync_api import sync_playwright
    if ar.bilder:
        os.makedirs(ar.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="hosttesten_"); port, pp = H.free_port(), H.free_port()
    log = open(os.path.join(tmp, "mw.log"), "w")
    pr = subprocess.Popen([sys.executable, mw, "--headless", "--bind", "127.0.0.1", "--port", str(port), "--host-modus", "--url-prefix", "/demo",
                           "--config", os.path.join(tmp, "d")], cwd=os.path.dirname(mw), stdout=log, stderr=subprocess.STDOUT,
                          env=dict(os.environ, **H.child_env(), MW_HOST_KI_AUTO="0"))
    ws = Webspace(pp, port); ws.ordner = ar.sim; base = f"http://127.0.0.1:{pp}"
    try:
        t0 = time.time(); c = 0
        while time.time() - t0 < 120 and pr.poll() is None and c != 200:
            try:
                c = H.get(base + "/demo/testen", timeout=5)[0]
            except OSError:
                pass
            time.sleep(.5)
        if not ok(c == 200, f"/demo/testen da ({time.time() - t0:.0f} s)"):
            return 1
        with sync_playwright() as p:
            arg = ["--no-proxy-server"] + (["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if ar.sim else [])
            exe = os.environ.get("CHROMIUM") or None
            br = p.chromium.launch(args=arg, executable_path=exe)

            def seite(ip, w=1366, h=768, touch=False, ua=None, lang="de-CH"):
                cx = br.new_context(viewport={"width": w, "height": h}, has_touch=touch, is_mobile=touch, user_agent=ua or "Test " + ip, locale=lang)
                pg = cx.new_page(); pg.err = []; pg.on("pageerror", lambda e: pg.err.append(str(e)[:200]))
                return pg
            print("A. Allein")
            pg = seite("A"); pg.goto(base + "/demo/testen", wait_until="domcontentloaded")
            ok(warte(pg, "() => /Erster Schritt/.test(document.getElementById('note').textContent)", 120 if ar.sim else 25), "Simulator verbindet sich von selbst, Hinweis zum ersten Schritt")
            ok(pg.frame_locator("#me").locator("body").inner_text(timeout=20000).strip() != "", "MoveEye im Rahmen da")
            pg.click("#note button"); ok(pg.evaluate("() => document.getElementById('note').hidden"), "Hinweis weggetippt")
            for name, w, h in (("pc", 1366, 768), ("ipad", 820, 1180), ("ipad_quer", 1180, 820), ("handy", 390, 844), ("handy_klein", 320, 568), ("handy_quer", 844, 390)):
                pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(300)
                pg.reload(wait_until="domcontentloaded"); warte(pg, "() => /Erster Schritt/.test(document.getElementById('note').textContent)", 40)
                ansichten(pg, name, ar.bilder)
            pg.set_viewport_size({"width": 1366, "height": 768})
            print("B. Besetzt")
            p2 = seite("B", 390, 844, True); p2.goto(base + "/demo/testen", wait_until="domcontentloaded")
            ok(warte(p2, "() => !document.getElementById('card').hidden"), "zweiter Besucher: Karte")
            k = p2.evaluate(KARTE)
            ok(k == ["Besetzt", "Warten", "Nur Simulator"] and not p2.evaluate("() => document.getElementById('sim').getAttribute('src')"), f"«Besetzt», Simulator lädt nicht {k}")
            if ar.bilder:
                p2.screenshot(path=os.path.join(ar.bilder, "besetzt.png"))
            p2.click("#card nav button >> nth=0")
            ok(warte(p2, "() => /Platz 1/.test(document.getElementById('card').textContent)"), "Warten: Platz 1")
            p2.click("#card nav button >> nth=0")
            ok(warte(p2, "() => /Gerade testet/.test(document.getElementById('card').textContent) || document.querySelector('#card nav button').textContent === 'Warten'"), "Nicht warten: wieder «Besetzt»")
            ok(pg.evaluate("() => document.getElementById('card').hidden") and not pg.err, f"der erste testet ungestört weiter {pg.err[:2]}")
            p2.click("text=Nur Simulator"); p2.wait_for_url("**/Sim/?moveeye=aus", timeout=10000); ok(True, "nur Simulator öffnet sich")
            pg.click("#mw-back"); pg.wait_for_url(base + "/", timeout=10000); ok(True, "× führt zur Homepage")
            pg.context.close(); p2.context.close()
            print("C. Webspace")
            ws.kopf = "Content-Security-Policy: sandbox allow-scripts allow-popups allow-forms\r\n"
            if not ar.sim:                                       # (the same visitor again: the seat is his own for 90 s)
                pg = seite("A"); pg.goto(base + "/demo/testen", wait_until="domcontentloaded")
                ok(warte(pg, "() => !document.getElementById('card').hidden || /Erster Schritt/.test(document.getElementById('note').textContent)", 25), "Sandbox: die Seite sagt, was ist")
                k = pg.evaluate(KARTE)
                ok(warte(pg, "() => /Erster Schritt/.test(document.getElementById('note').textContent)", 40), f"/Sim/ in der Sandbox verbindet sich, nach dem Schliessen wieder dran {k}"); pg.context.close()
            for i, kopf in enumerate(("X-Frame-Options: DENY\r\n", "Content-Security-Policy: frame-ancestors 'none'\r\n")):
                ws.kopf = kopf; pg = seite("A", 390, 844, True)
                pg.goto(base + "/demo/testen", wait_until="domcontentloaded")
                ok(warte(pg, "() => /einem Fenster/.test(document.getElementById('card').textContent)", 40), "gesperrt: Karte"); k = pg.evaluate(KARTE)
                ok(k == ["In einem Fenster geht es nicht", "Zwei Fenster", "Nur Simulator"], f"{kopf.strip()}: {k}")
                if ar.bilder and not i:
                    pg.screenshot(path=os.path.join(ar.bilder, "gesperrt.png"))
                pg.click("#card nav button >> nth=0"); k = pg.evaluate(KARTE)
                ok(k and k[0] == "Zwei Fenster" and "Simulator" in k and "MoveEye" in k, f"Weg mit zwei Fenstern {k}")
                with pg.expect_popup() as po:
                    pg.click("#card nav button >> nth=1")
                ok(po.value.url.rstrip("/").endswith("/demo"), f"MoveEye im zweiten Fenster {po.value.url}")
                if not i:
                    pg.context.close()
            print("D. Speicher, Sprachen")
            pg.goto(base + "/", wait_until="domcontentloaded"); pg.evaluate("() => sessionStorage.setItem('mw.testen.lauf', '1')")
            pg.goto(base + "/demo/testen", wait_until="domcontentloaded"); warte(pg, "() => !document.getElementById('card').hidden"); k = pg.evaluate(KARTE)
            ok(k == ["Zu wenig Speicher", "Nur Simulator", "Nochmals versuchen"], f"nach einem Absturz: {k}")
            pg.context.close()
            for lang, wort in (("fr", "Partagé"), ("it", "Diviso"), ("rm", "Dividì"), ("en", "Split")):
                pg = seite("L", 320, 568, True, lang=lang); pg.goto(base + "/demo/testen?lang=" + lang, wait_until="domcontentloaded"); warte(pg, "() => document.querySelector('[data-v=split] span').textContent")
                pg.wait_for_timeout(300)
                a = pg.evaluate(LAGE); w = pg.inner_text("[data-v=split]").strip()
                ok(w == wort and a["seg"] and a["sw"] <= a["W"], f"{lang}: «{w}», Leiste passt auf 320 px")
                ok(not pg.err, f"{lang}: keine JS-Fehler {pg.err[:2]}"); pg.context.close()
            br.close()
    finally:
        pr.terminate()
        try:
            pr.wait(10)
        except subprocess.TimeoutExpired:
            pr.kill()
        ws.close(); shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: " + "; ".join(FAIL) if FAIL else "host_testen: alles gut")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
