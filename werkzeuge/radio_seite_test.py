#!/usr/bin/env python3
"""Mini-Seite «Radio Pilatus» (radio/index.html) im Browser prüfen, ohne echtes Internet: Sender und Verzeichnis sind nachgebaut.
Aufruf: python3 werkzeuge/radio_seite_test.py [--bild DATEI.png]"""
import argparse, io, math, pathlib, struct, wave
from playwright.sync_api import sync_playwright

WURZEL = pathlib.Path(__file__).resolve().parent.parent
SEITE = (WURZEL / "radio" / "index.html").read_text(encoding="utf-8")
RESERVE = "https://stream.streambase.ch/radiopilatus/mp3-192/direct/"
fehler = []


def pruefe(gut, text):
    print(("  ✓ " if gut else "  ✗ ") + text)
    if not gut:
        fehler.append(text)


def ton(sekunden=60):
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
        w.writeframes(b"".join(struct.pack("<h", int(3000 * math.sin(i / 3))) for i in range(8000 * sekunden)))
    return b.getvalue()


def main():
    a = argparse.ArgumentParser(); a.add_argument("--bild"); a = a.parse_args()
    klang = ton()
    lage = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=user-gesture-required"])

        def oeffnen(treffer, kaputt=(), breite=390):
            lage.clear(); lage.update(abrufe=[], verzeichnis=0)
            s = b.new_page(viewport={"width": breite, "height": 700})
            s.on("pageerror", lambda e: fehler.append("Skriptfehler: %s" % e))

            def weg(r):
                u = r.request.url
                if u.startswith("https://seite.test/"):
                    return r.fulfill(body=SEITE, content_type="text/html; charset=utf-8")
                if ".api.radio-browser.info/" in u:
                    lage["verzeichnis"] += 1
                    if treffer is None:
                        return r.abort()
                    return r.fulfill(json=treffer, headers={"access-control-allow-origin": "*"})
                lage["abrufe"].append(u)
                if u in kaputt:
                    return r.fulfill(status=404, body="")
                return r.fulfill(body=klang, content_type="audio/wav")
            s.route("**/*", weg)
            s.goto("https://seite.test/radio/")
            s.wait_for_timeout(500)
            return s

        def stand(s, text, frist=6000):
            try:
                s.wait_for_function("t => document.getElementById('z').textContent === t", arg=text, timeout=frist)
                return True
            except Exception:
                return False

        gut = [{"name": "Radio Pilatus Extra", "url_resolved": "https://falsch.test/x"}, {"name": "Radio Pilatus", "url_resolved": "http://unsicher.test/x"},
               {"name": " radio pilatus ", "url_resolved": "https://neu.test/live"}]
        s = oeffnen(gut)
        pruefe(stand(s, "aus") and not lage["abrufe"], "beim Öffnen «aus», kein Ton geladen")
        if a.bild:
            s.screenshot(path=a.bild)
        s.click("#k")
        pruefe(stand(s, "spielt"), "Play: «spielt»")
        pruefe(lage["abrufe"][0] == "https://neu.test/live", "Adresse aus dem Verzeichnis, genauer Name und nur https")
        pruefe(s.get_attribute("#k", "aria-label") == "Pause", "Knopf zeigt Pause")
        pruefe(s.evaluate("navigator.mediaSession.metadata.title + '|' + navigator.mediaSession.playbackState") == "Radio Pilatus|playing", "Titel für den Sperrbildschirm")
        n = len(lage["abrufe"]); s.click("#k")
        pruefe(stand(s, "aus"), "Pause: «aus»")
        s.wait_for_timeout(1500)
        pruefe(len(lage["abrufe"]) == n, "nach Pause wird nichts mehr geladen")
        s.click("#k")
        pruefe(stand(s, "spielt") and len(lage["abrufe"]) > n, "Play nochmals: neuer Abruf, wieder live")
        s.close()

        s = oeffnen(None); s.click("#k")
        pruefe(stand(s, "spielt") and lage["abrufe"][0] == RESERVE and lage["verzeichnis"] == 3, "Verzeichnis weg: drei Server versucht, Reserve spielt")
        s.close()
        s = oeffnen(gut, kaputt=("https://neu.test/live",)); s.click("#k")
        pruefe(stand(s, "spielt") and RESERVE in lage["abrufe"], "Adresse kaputt: Reserve spielt")
        s.close()
        s = oeffnen(gut, kaputt=("https://neu.test/live", RESERVE)); s.click("#k")
        pruefe(stand(s, "geht nicht") and s.get_attribute("#k", "aria-label") == "Play", "alles kaputt: «geht nicht», Play möglich")
        s.close()
        for w in (320, 390, 820):
            s = oeffnen(gut, breite=w)
            pruefe(s.evaluate("document.documentElement.scrollWidth <= innerWidth && document.querySelector('h1').getClientRects().length === 1"
                              " && document.querySelector('h1').offsetHeight < 30"), "%d px: passt, Name auf einer Zeile" % w)
            s.close()
        b.close()
    print("radio_seite_test: " + ("ROT, %d Fehler" % len(fehler) if fehler else "alles grün"))
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main())
