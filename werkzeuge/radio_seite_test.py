#!/usr/bin/env python3
"""Mini-Seite «Radio Pilatus» (radio/index.html) im Browser prüfen, ohne echtes Internet: Sender, Verzeichnis und der MoveEye-Stand
(STATUS.md im Zweig briefkasten, Nr. haupt-70) sind nachgebaut.
Aufruf: python3 werkzeuge/radio_seite_test.py [--bild DATEI.png]"""
import argparse, datetime, io, math, pathlib, struct, wave
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

WURZEL = pathlib.Path(__file__).resolve().parent.parent
SEITE = (WURZEL / "radio" / "index.html").read_text(encoding="utf-8")
RESERVE = "https://stream.streambase.ch/radiopilatus/mp3-192/direct/"
STAND = "https://raw.githubusercontent.com/DonElektro/MotionWatch/briefkasten/"
fehler = []


def zeit(minuten=0):
    return (datetime.datetime.now(ZoneInfo("Europe/Zurich")) - datetime.timedelta(minutes=minuten)).strftime("%d.%m. %H:%M")


def status(alter=5, **w):
    f = {"Zeit": zeit(alter), "Teil": "Stand im Radiofenster (haupt-70)", "Prozent": "60", "Macht gerade": "baut die Radio-Seite um", "Fertig": "19:50–20:20",
         "Wartet auf Besitzer": "nichts", "Problem": "keines", **w}
    return "\n".join("%s: %s" % (k, x) for k, x in f.items() if k != "mehr") + "\n" + f.get("mehr", "")


RUHT = status(6000, Teil="noch nicht gestartet", Prozent="0", Fertig="offen", **{"Macht gerade": "nicht gestartet, wartet"})
NORMAL = {"haupt": status(mehr="Veröffentlicht: MoveEye 5.43.0 | 28.12. 19:04 | Spurlos\nVeröffentlicht: MoveEye 5.42.1 | 28.12. 00:25 | Fehler\n"
                               "Veröffentlicht: Gehäuse 6.3.7 | 14.12. 14:50 | Servo\nTest: Pflanzen im Spiel | wenn du magst | x\n"),
          "sim": status(30, Teil="Testrechner im Organigramm", Prozent="100", **{"Macht gerade": "schläft, fertig", "Wartet auf Besitzer": "nichts, ein Wechsel ist vorgeschlagen"},
                        mehr="Veröffentlicht: Sim 3.99.0 | 27.12. 11:37 | alt\nVeröffentlicht: Sim 3.143.0 | 28.12. 16:45 | Tests\nTest: Pflanzen im Spiel | wenn du magst | y\n"),
          "moveeye": RUHT, "gehaeuse": RUHT, "robi": RUHT, "expedition": RUHT, "haeuser": RUHT}
CHATS = len(NORMAL)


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

        def oeffnen(treffer, kaputt=(), breite=390, stand=NORMAL, hoehe=700):
            lage.clear(); lage.update(abrufe=[], verzeichnis=0, stand=0, fach=dict(stand or {}))
            s = b.new_page(viewport={"width": breite, "height": hoehe})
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
                if u.startswith(STAND):
                    lage["stand"] += 1
                    t = lage["fach"].get(u[len(STAND):].split("/")[0])
                    if t == 404:
                        return r.fulfill(status=404, body="404: Not Found", headers={"access-control-allow-origin": "*"})
                    return r.fulfill(body=t, content_type="text/plain; charset=utf-8", headers={"access-control-allow-origin": "*"}) if t else r.abort()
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
        # MoveEye-Stand unter dem Radio (Nr. haupt-70)
        text = lambda s: s.inner_text("#s")
        s = oeffnen(gut, hoehe=664)
        t = text(s)
        pruefe("Du: nichts zu tun" in t and "keine Probleme" in t and s.locator("#s .gut").count() == 1, "Stand: nichts zu tun, keine Probleme")
        pruefe(s.locator("#s .b").count() == 1 and "60 %" in t and "fertig 19:50–20:20" in t, "nur die laufende Arbeit, mit Prozent und Ende")
        pruefe("Offene Tests\n1" in t and t.count("Pflanzen im Spiel") == 1, "offene Tests, doppelte nur einmal")
        pruefe("Draussen: MoveEye 5.43.0 (28.12. 19:04) · Sim 3.143.0 (28.12. 16:45) · Gehäuse 6.3.7 (14.12. 14:50)" in t, "letzte Versionen mit Uhrzeit, die höchste Nummer gilt")
        pruefe(t.strip().splitlines()[-1].startswith("Stand ") and ":" in t.strip().splitlines()[-1], "unten «Stand HH:MM»")
        pruefe(s.evaluate("document.documentElement.scrollHeight <= innerHeight"), "iPhone (390 × 664): ohne Scrollen")
        s.click("#k"); stand(s, "spielt")
        pruefe(s.evaluate("navigator.mediaSession.metadata.artist") == "Du: nichts zu tun · Stand im Radiofenster 60 %", "wichtigste Zeile beim Radio (Sperrbildschirm)")
        if a.bild:
            s.screenshot(path=a.bild.replace(".png", "_stand.png"))
        lage["fach"]["haupt"] = status(**{"Wartet auf Besitzer": "Codewort zu <img src=x onerror=alert(1)>", "Problem": "Prüfung rot"}); n = lage["stand"]
        s.evaluate("Date.now = (d => () => d() + 120000)(Date.now); document.dispatchEvent(new Event('visibilitychange'))"); s.wait_for_timeout(500)
        t = text(s)
        pruefe(lage["stand"] == n + CHATS and "Du: Codewort zu <img src=x" in t and s.locator("#s img").count() == 0 and s.locator("#s .du").count() == 1, "zurück auf der Seite: neu geholt, Fremdes nur als Text")
        pruefe("Prüfung rot" in t and s.locator("#s .rot").count() == 1 and "keine Probleme" not in t, "Problem sichtbar")
        pruefe(s.evaluate("navigator.mediaSession.metadata.artist").startswith("Du: Codewort") and s.inner_text("#z") == "spielt", "Zeile beim Radio nachgeführt, es spielt weiter")
        s.close()
        s = oeffnen(gut, stand={**NORMAL, "haupt": status(200)})
        pruefe(s.locator("#s .t.alt").count() == 1 and "Stand " + zeit(200)[:6] in text(s), "alter Stand grau, mit seiner Zeit")
        s.close()
        s = oeffnen(gut, stand=None)
        pruefe("nicht erreichbar" in text(s), "Stand weg: Hinweis"); s.click("#k")
        pruefe(stand(s, "spielt") and s.evaluate("navigator.mediaSession.metadata.artist") == "Live", "Stand weg: das Radio spielt trotzdem")
        s.close()
        s = oeffnen(gut, stand={k: "Unsinn\n::::\nProzent: abc\nMacht gerade: x\n" for k in NORMAL}); s.click("#k")
        pruefe(stand(s, "spielt") and "0 %" in text(s), "Unsinn im Stand: kein Skriptfehler, Radio spielt")
        s.close()
        # alle Chats (Nr. haupt-152): drei Kacheln, die übrigen in einer Zeile, alte Stände zuletzt, beendete Chats stören nicht
        arbeitet = {k: status(200 if k == "haupt" else 5, Teil="Teil " + k, Prozent=str(20 + i), **{"Macht gerade": "baut"}) for i, k in enumerate(NORMAL)}
        s = oeffnen(gut, stand={**arbeitet, "gehaeuse": RUHT})
        t = text(s)
        pruefe(s.locator("#s .b").count() == 3 and all("Teil " + k in t for k in ("sim", "moveeye", "robi")), "sechs arbeiten: drei Kacheln, die frischen zuerst")
        pruefe("Dazu: Expedition 25 % · Häuser 26 % · Haupt-Chat 20 %" in t, "die übrigen mit Name und Prozent, alter Stand zuletzt")
        s.close()
        s = oeffnen(gut, stand={**NORMAL, "robi": status(Teil="Zweibeiner", Prozent="98"), "expedition": 404, "haeuser": 404})
        t = text(s)
        pruefe("Zweibeiner" in t and "98 %" in t and "Dazu:" not in t, "Robi mit eigener Kachel, bei drei oder weniger keine Zusatzzeile")
        n = lage["stand"]; vorher = t.strip().splitlines()[-1]
        s.evaluate("Date.now = (d => () => d() + 3600000)(Date.now); document.dispatchEvent(new Event('visibilitychange'))"); s.wait_for_timeout(500)
        pruefe(lage["stand"] == n + CHATS and text(s).strip().splitlines()[-1] != vorher and "alt" not in (s.get_attribute("#s", "class") or ""),
               "beendeter Chat (Fach weg): der Stand läuft trotzdem weiter")
        s.close()
        voll = status(Teil="Ein sehr langer Name für eine laufende Arbeit mit allem Drum und Dran", **{"Macht gerade": "macht gerade etwas mit einer langen Beschreibung " * 3,
                      "Wartet auf Besitzer": "Veröffentlichen von MoveEye 5.44.0, getippt im Haupt-Chat"})
        for w in (320, 390):
            s = oeffnen(gut, breite=w, stand={k: voll for k in NORMAL})
            pruefe(s.evaluate("document.documentElement.scrollWidth <= innerWidth"), "%d px: lange Texte bleiben in der Breite" % w)
            s.close()
        s = b.new_page(viewport={"width": 390, "height": 700}); s.clock.install(); takt = []
        s.route("**/*", lambda r: (takt.append(1) if r.request.url.startswith(STAND) else 0, r.fulfill(body=SEITE if "seite.test" in r.request.url else NORMAL["haupt"],
                content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}))[-1])
        s.goto("https://seite.test/radio/"); s.wait_for_timeout(300); n = len(takt); s.clock.fast_forward(5 * 60000 + 1000); s.wait_for_timeout(500)
        pruefe(n == CHATS and len(takt) == 2 * CHATS, "holt den Stand alle 5 Min. selbst")
        s.close()
        b.close()
    print("radio_seite_test: " + ("ROT, %d Fehler" % len(fehler) if fehler else "alles grün"))
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main())
