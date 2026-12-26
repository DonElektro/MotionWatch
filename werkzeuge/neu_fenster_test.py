#!/usr/bin/env python3
"""Test Fenster «Neu in dieser Version» im Browser und im Pi-Fenster (Teile 137, 530, 550, 570; Besitzer 23.12.2026 15:24, Codewort).

Entscheide: Zeile antippen = Menü geht auf, ✓ · kommt auf der Hauptseite wieder, bis alle ✓ oder OK · «Später» / daneben: Ruhe, bis die App neu geöffnet wird (Besitzer 25.12.2026 09:26) ·
gemeinsam für alle Geräte · ältere Versionen zugeklappt · Tippflächen mindestens 44 px · Klassisch und Apple.

  python3 werkzeuge/neu_fenster_test.py [--datei X.py] [--bilder ORDNER] [--nur web|fenster]

  1. Handy 390 (Klassisch) und iPad 820 (Apple): Aufbau, 44 px, passt in den Bildschirm, höchstens 3 Bildschirme Inhalt
  2. «Später» und daneben tippen: nach dem Laden Ruhe, App neu geöffnet wieder da, nichts gesehen; einmal pro Laden; auch auf /settings (Besitzer 25.12.2026 01:49)
  3. JEDER Link: antippen → Adresse stimmt, Seite geht auf (kein Fehler, kein leeres Bild), zurück → ✓ da; das zweite Gerät sieht denselben Stand
  4. alle ✓ → kommt nicht mehr; OK → weg, auf beiden Geräten; der Schalter in den Einstellungen ist auf der Webseite erreichbar
  5. Familie (darf nicht abhaken): Texte ohne Link, ihr OK gilt nur in ihrem Browser
  6. Pi-Fenster (echtes tkinter unter Xvfb): gleiche Zeilen, Klick setzt ✓ und öffnet die Seite, «Später», OK, folgt dem Handy
"""
import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

import ausgelassen

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from rechte_schutz_test import Geraet, PASSWORT  # noqa: E402
from neu_in_test import neueste  # noqa: E402

ALT = "5.23.0"                                                # zuletzt gesehen: 5.24 bis heute sind neu
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def web(datei, bilder):
    from playwright.sync_api import sync_playwright
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    G = Geraet(datei, port)
    G.einst_aendern(lambda c: c.update(news_seen_web=ALT, news_seen_tk="", news_links="on", tours_auto=False))
    try:
        G.start()
        c, j = G.req("/api/users", {"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        ok(c == 200 and j.get("ok"), "Benutzerin (Familie) angelegt")
        stand = lambda **k: G.req("/api/news?lang=de", **k)[1]

        def frisch():                                         # Stand vor dem Update wiederherstellen
            G.stop(); G.einst_aendern(lambda c: c.update(news_seen_web=ALT, news_seen_tk="", news_ticks=[])); G.start()
        with sync_playwright() as pw:
            br = pw.chromium.launch()

            def geraet(b, h, stil, wer="admin", hell=False):
                ctx = br.new_context(viewport={"width": b, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=2, locale="de-CH", color_scheme="light" if hell else "dark",
                                     http_credentials={"username": wer, "password": PASSWORT if wer == "admin" else "anna-pass-1"})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-stil','%s')}catch(e){}" % stil)
                pg = ctx.new_page(); pg.js = []
                pg.on("pageerror", lambda e: pg.js.append(pg.url + " " + str(e)[:200]))
                return pg

            def haupt(pg, da=True):
                pg.goto(G.base + "/")
                try:
                    pg.wait_for_selector(".nws", timeout=15000 if da else 5000)
                    pg.wait_for_function("() => { const c = document.querySelector('.nws-card'); return !!c && !c.getAnimations().some(x => x.playState === 'running'); }", timeout=10000)   # eingeblendet (0.2 s, ab 95 %): erst dann messen
                    return True
                except Exception:
                    return False
            hd, ip = geraet(390, 844, "classic"), geraet(820, 1180, "apple")
            print("1) Aufbau", flush=True)
            for pg, name in ((hd, "Handy Klassisch"), (ip, "iPad Apple")):
                if not ok(haupt(pg), name + ": das Fenster erscheint auf der Hauptseite"):
                    return
                m = pg.evaluate("""() => { const c = document.querySelector('.nws-card'), r = c.getBoundingClientRect(), t = [...c.querySelectorAll('.nws-r,button,summary')].filter(e => e.getClientRects().length);
                    return {h: innerHeight, w: innerWidth, r: [r.left, r.top, r.right, r.bottom], sh: c.scrollHeight, sw: c.scrollWidth - c.clientWidth, klein: t.filter(e => e.getBoundingClientRect().height < 44).length, n: t.length, ueber: [...c.querySelectorAll('.nws-r')].filter(e => e.scrollHeight > e.clientHeight + 1 || e.lastChild.getBoundingClientRect().bottom > e.getBoundingClientRect().bottom + 1).length,
                      text: c.innerText, zu: [...c.querySelectorAll('.nws-old')].filter(e => !e.open).length, alt: c.querySelectorAll('.nws-old').length, apple: document.documentElement.classList.contains('mw-apple')}; }""")
                ok(m["r"][0] >= 0 and m["r"][1] >= 0 and m["r"][2] <= m["w"] and m["r"][3] <= m["h"] and m["sw"] <= 0, name + ": passt in den Bildschirm, nichts seitlich %s" % m["r"])
                ok(m["klein"] == 0 and m["n"] >= 4, name + ": alle %d Tippflächen mindestens 44 px" % m["n"])
                ok(m["ueber"] == 0, name + ": keine Zeile läuft in die nächste")
                ok(m["sh"] <= 3 * m["h"], name + ": Inhalt höchstens 3 Bildschirme (%.1f)" % (m["sh"] / m["h"]))
                ok(m["alt"] >= 1 and m["zu"] == m["alt"], name + ": %d ältere Versionen zugeklappt" % m["alt"])
                ok(m["apple"] == (name == "iPad Apple") and "Neu in dieser Version" in m["text"] and "OK, alles gesehen" in m["text"] and "Später" in m["text"] and " von " in m["text"], name + ": Titel, Zähler, Knöpfe, Stil")
            if bilder:
                hd.screenshot(path=os.path.join(bilder, "neu_handy_klassisch.png"))
                ip.screenshot(path=os.path.join(bilder, "neu_ipad_apple.png"))
                for n, s, h in (("neu_handy_apple", "apple", False), ("neu_handy_apple_hell", "apple", True)):
                    x = geraet(390, 844, s, hell=h); haupt(x); x.wait_for_timeout(400); x.screenshot(path=os.path.join(bilder, n + ".png")); x.context.close()

            print("2) «Später», daneben, einmal pro Laden", flush=True)
            hd.locator(".nws button", has_text="Später").tap()
            ok(hd.locator(".nws").count() == 0, "«Später»: zu")
            hd.wait_for_timeout(3000)
            ok(hd.locator(".nws").count() == 0, "im selben Laden kommt es nicht nochmals")
            auf = lambda: hd.evaluate("sessionStorage.clear()")       # die App neu geöffnet (Besitzer 25.12.2026 09:26)
            ok(not haupt(hd, False), "neu geladen: «Später» gilt noch")
            auf(); ok(haupt(hd), "App neu geöffnet: wieder da")
            hd.touchscreen.tap(195, 12); hd.wait_for_timeout(300)
            ok(hd.locator(".nws").count() == 0 and not haupt(hd, False), "daneben getippt: gilt gleich wie «Später»")
            auf()
            ok(not any(r["ok"] for g in stand()["groups"] for r in g["rows"]), "nichts gilt als gesehen")
            hd.goto(G.base + "/settings")
            try:
                hd.wait_for_selector(".nws", timeout=15000); auch = True
            except Exception:
                auch = False
            ok(auch, "auch auf «Einstellungen» (jede Hauptseite, Besitzer 25.12.2026 01:49; alle Seiten: neu_in_test.py)")

            print("3) jeder Link", flush=True)
            zeilen = [(g["v"], r) for g in stand()["groups"] for r in g["rows"]]
            ok(len(zeilen) >= 4 and all(r["href"] for _v, r in zeilen), "%d Zeilen, alle mit Link" % len(zeilen))
            for i, (v, r) in enumerate(zeilen):
                pg, zwei = (hd, ip) if i % 2 == 0 else (ip, hd)
                if not ok(haupt(pg), "%s: Fenster wieder da" % r["id"]):
                    break
                for d in pg.locator(".nws-old").all():
                    d.locator("summary").tap()
                z = pg.locator('.nws-r', has_text=r["n"] or r["t"][:40]).first
                z.scroll_into_view_if_needed(); bx = z.bounding_box()
                pg.touchscreen.tap(bx["x"] + bx["width"] - 6, bx["y"] + 6)      # die ganze Zeile zählt, auch ihr Rand
                try:
                    pg.wait_for_url(lambda u: u != G.base + "/", timeout=10000)
                except Exception:
                    pass
                blatt = "blatt=1" in r["href"]
                for versuch in range(3):                      # eine Einstellung, die es nur in «Experte» gibt: die Seite schaltet nach ~4 s um und lädt neu (530 keyOpen)
                    pg.wait_for_load_state("load"); pg.wait_for_timeout(3500)
                    try:
                        da = pg.evaluate("() => ({p: location.pathname + location.search, t: document.body.innerText.trim().slice(0, 4000), nws: !!document.querySelector('.nws'), blt: !!document.querySelector('[id^=blt],[class*=blt-],[id^=bs-],[class^=bs-]')})")
                        break
                    except Exception as e:
                        if "context was destroyed" not in str(e) or versuch == 2:
                            raise
                pfad = re.split(r"[?#]", r["href"])[0]
                ok(re.split(r"[?#]", da["p"])[0].rstrip("/") == pfad.rstrip("/") and len(da["t"]) > 60 and "Not Found" not in da["t"] and not da["nws"], "%s → %s: %s" % (r["id"], r["href"], " ".join(da["t"].split())[:110]))
                if blatt:
                    ok("Blatt" in da["t"], "Blatt-Scanner ist offen")
                if "touren=1" in r["href"]:
                    ok(pg.evaluate("() => { const e = document.querySelector('#kt'), b = e && e.getBoundingClientRect(); return !!b && b.height > 0 && b.top < innerHeight && b.bottom > 0; }"), "der Kasten «Touren» ist im Bild")
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, "ziel_%d_%s.png" % (i, r["id"].replace(":", "_"))))
                rest = [x for g in stand()["groups"] for x in g["rows"] if x["ok"]]
                if i < len(zeilen) - 1:
                    ok(len(rest) == i + 1, "%s ist gesehen (%d von %d)" % (r["id"], len(rest), len(zeilen)))
                    ok(haupt(zwei) and zwei.locator(".nws-o.on").count() == i + 1, "das zweite Gerät zeigt %d ✓" % (i + 1))
                    if bilder and i == 0:
                        zwei.screenshot(path=os.path.join(bilder, "neu_mit_haken.png"))
            print("4) erledigt", flush=True)
            ok(not stand()["show"] and not haupt(hd, False) and not haupt(ip, False), "alle Zeilen ✓: kommt auf keinem Gerät mehr")
            hd.goto(G.base + "/settings#s=sec%3AUpdates")
            try:
                hd.wait_for_function("() => document.querySelector('#ms-page [data-key=\"news_popup\"]')", timeout=25000)      # «Einfach»: schaltet zuerst auf «Experte»
            except Exception:
                pass
            hd.wait_for_timeout(1500)
            ok(hd.evaluate("""() => { const e = document.querySelector('#ms-page [data-key="news_popup"]'); if (!e) return false; (e.closest('.row, label') || e).scrollIntoView({block: 'center'}); const r = (e.closest('.row, label') || e).getBoundingClientRect(); return r.height > 0 && r.top >= 0 && r.bottom <= innerHeight; }"""),
               "Schalter «Nach Update zeigen, was neu ist» ist auf der Webseite da (Einstellungen → Updates)")
            frisch()
            ok(haupt(hd) and haupt(ip), "neues Update nachgestellt: wieder da")
            hd.locator(".nws button", has_text="OK, alles gesehen").tap(); hd.wait_for_timeout(700)
            ok(hd.locator(".nws").count() == 0 and not haupt(hd, False) and not haupt(ip, False), "OK: weg, auch auf dem anderen Gerät")
            print("5) Familie", flush=True)
            frisch()
            fa = geraet(390, 844, "classic", "Anna")
            ok(haupt(fa) and fa.locator(".nws a").count() == 0 and fa.locator(".nws-r").count() >= 4, "Familie: Texte ohne Links")
            ok(G.req("/api/news", {"tick": zeilen[0][1]["id"]}, wer="Anna")[0] == 403 and G.req("/api/news", {"seen": True}, wer="Anna")[0] == 403, "Familie kann nicht gemeinsam abhaken (403)")
            fa.locator(".nws button", has_text="OK, alles gesehen").tap()
            ok(not haupt(fa, False) and stand()["show"], "ihr OK gilt nur in ihrem Browser")
            ok(G.req("/api/news", {"tick": "<b>x</b>"})[1].get("show") is True and "<b>" not in str(stand()), "unbekannte Kennung wird nicht gemerkt")
            js = hd.js + ip.js + fa.js
            ok(not js, "keine JavaScript-Fehler %s" % js[:3])
            br.close()
    finally:
        G.stop()
        ok("Traceback (most recent call last)" not in G.log(), "kein Traceback im Protokoll")
        shutil.rmtree(G.tmp, ignore_errors=True)


def fenster_innen(datei, bilder):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_neu_tk_")
    ns = {"__name__": "mw_neu_tk", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    import tkinter as tk
    App, CFG = ns["App"], ns["CFG"]
    ns["save_settings"] = lambda *a, **k: None
    root = tk.Tk(); root.geometry("300x100+0+0"); ns["apply_theme"]()
    a = object.__new__(App); a.root = root; offen = []; a._open_page = offen.append
    CFG.update(news_seen_web=ALT, news_seen_tk="", news_ticks=[], news_links="on", lang="de")

    def alle(w):
        return [w] + [x for c in w.winfo_children() for x in alle(c)]
    top = lambda: next((w for w in root.winfo_children() if isinstance(w, tk.Toplevel)), None)
    mit = lambda t: next((w for w in alle(top()) if w.winfo_class() in ("Label", "Button") and t in str(w.cget("text"))), None)

    knopf = lambda t: next((w for w in alle(top()) if w.winfo_class() == "Button" and str(w.cget("text")) == t), None)   # eine Neuerung darf «Später» im Text nennen

    def foto(n):
        if bilder:
            from PIL import ImageGrab
            root.update(); time.sleep(0.3); root.update(); t = top()
            ImageGrab.grab(bbox=(t.winfo_rootx(), t.winfo_rooty(), t.winfo_rootx() + t.winfo_width(), t.winfo_rooty() + t.winfo_height())).save(os.path.join(bilder, n + ".png"))
    a._news(); root.update()
    if not ok(top() is not None, "Pi-Fenster: «Neu in dieser Version» erscheint"):
        return 1
    g = ns["news_state"]("tk")["groups"]
    ok(all(mit(r["n"] or r["t"]) and mit(r["l"]) for r in g[0]["rows"]) and (mit("Kleines und Korrekturen") if g[0]["rows"] else mit(g[0]["small"][0])) and knopf("OK, alles gesehen") and knopf("Später"), "Zeilen, Links, Kleines, Knöpfe")
    erste = lambda x: x["rows"][0]["n"] if x["rows"] else x["small"][0]   # Version «keine» (nur Kleines, z. B. 5.32.0) kann auch an zweiter Stelle stehen
    ok(len(g) < 2 or (mit("▸ MoveEye " + g[1]["v"]) and not mit(erste(g[1]))), "ältere Versionen zugeklappt")
    foto("pi_fenster")
    mit("▸ MoveEye " + g[1]["v"]).event_generate("<Button-1>"); root.update()
    ok(mit(erste(g[1])) is not None and top().winfo_height() <= 900, "aufgeklappt, Höhe %d" % top().winfo_height())
    kn = knopf("Später"); ok(kn.winfo_rooty() + kn.winfo_height() <= top().winfo_rooty() + top().winfo_height(), "die Knöpfe bleiben im Fenster")
    cv = next(w for w in alle(top()) if w.winfo_class() == "Canvas" and w.winfo_width() > 200)
    inhalt = cv.winfo_children()[0]
    if inhalt.winfo_height() > cv.winfo_height():            # longer than the screen: the wheel reaches the last line
        for _ in range(80):
            top().event_generate("<Button-5>"); root.update()
        ok(inhalt.winfo_rooty() + inhalt.winfo_height() <= cv.winfo_rooty() + cv.winfo_height() + 20, "langer Inhalt rollt bis zur letzten Zeile")
    knopf("Später").invoke(); root.update()
    ok(top() is None and not CFG["news_ticks"] and ns["news_state"]("tk")["show"], "«Später»: zu, nichts gesehen")
    a._news(); root.update()
    gz = next(x for x in g if x["rows"]); z = gz["rows"][0]   # zuoberst «keine» (nur Kleines, z. B. 5.32.0): die erste Version mit Zeilen aufklappen
    if gz is not g[0]:
        mit("▸ MoveEye " + gz["v"]).event_generate("<Button-1>"); root.update()
    mit(z["n"] or z["t"]).event_generate("<Button-1>"); root.update()
    ok(offen == [z["href"]] and CFG["news_ticks"] == [z["id"]], "Klick auf die Zeile: Seite offen, ✓ gemerkt")
    foto("pi_fenster_haken")
    ns["news_seen"]("web")                                    # am Handy erledigt
    t0 = time.time()
    while top() is not None and time.time() - t0 < 8:
        root.update(); time.sleep(0.05)
    ok(top() is None, "am Handy erledigt: das Pi-Fenster geht von selbst zu")
    CFG.update(news_seen_web=ALT, news_seen_tk=ALT); a._news(); root.update(); knopf("OK, alles gesehen").invoke(); root.update()
    ok(top() is None and not ns["news_state"]("web")["show"], "OK: erledigt, auch im Browser")
    root.destroy()
    return 1 if FEHLER else 0


def fenster(datei, bilder):
    print("6) Pi-Fenster", flush=True)
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode or not (os.environ.get("DISPLAY") or shutil.which("Xvfb")):
        print("  übersprungen: kein tkinter oder kein Xvfb"); ausgelassen.melden("Pi-Fenster", "tkinter oder Xvfb fehlt"); return
    env, xv = dict(os.environ), None
    if not env.get("DISPLAY"):
        n = 90 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x1200x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        ok(subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", bilder], env=env, timeout=300).returncode == 0, "Pi-Fenster in Ordnung")
    finally:
        if xv:
            xv.terminate()


def main():
    ap = argparse.ArgumentParser(description="Fenster «Neu in dieser Version»")
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--nur", default="", choices=["", "web", "fenster"])
    ap.add_argument("--innen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    if a.innen:
        return fenster_innen(datei, a.bilder)
    if a.nur != "fenster":
        web(datei, a.bilder)
    if a.nur != "web":
        fenster(datei, a.bilder)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
