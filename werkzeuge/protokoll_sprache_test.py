#!/usr/bin/env python3
"""Test «Protokoll in deiner Sprache» (Teil 639zzzzzzzzzzzzzzp, Besitzer 22.12.2026) – ohne Netz, Temp-Ordner.

    1. Tabelle: Abdeckung je Sprache in Zahlen (werkzeuge/protokoll_sprache.py). Ein log_event ohne Übersetzung ist ein HINWEIS, nicht Rot;
       rot sind nur kaputte Übersetzungen (Platzhalter, Aufbau) und Deutsch unter 90 % (dann fehlt die Tabelle).
    2. Jedes Muster mit eingesetzten Werten: in allen vier Sprachen ohne Rest von {…}, alle Werte noch da.
    3. Beispiele: Zusätze, Listen, Absender, Statuszeile, letzter Push-Grund; Namen in «…» und fremder Text bleiben.
    4. /api/log: mit ?lang= jede Zeile auch als «tr», «text» bleibt das Original; ohne ?lang= wie bisher; Suche in beiden Sprachen, Filter
       nach Art und «Nur Wichtiges»; /api/state: notify_status unverändert, dazu notify_status_txt.
    5. Gespeicherte Datei, Herunterladen und STATE["events"] unverändert englisch; ohne Zusatz-ZIP (kein Haken) überall das Original.
    6. Fremder Text mit HTML bleibt Text (Seite setzt nur über textContent ein).
    7. Tempo: 5000 verschiedene Zeilen.

  python3 werkzeuge/protokoll_sprache_test.py [--datei X.py]
"""
import argparse
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import protokoll_sprache as PS                              # noqa: E402
from protokoll_wer_test import FEHLER, laden, neueste, ok   # noqa: E402


def einsetzen(muster):
    """Muster mit Werten füllen: {0} -> «Q70Q» (kein bekanntes Wort), {a} -> dasselbe (unbekannter Baustein)"""
    werte = []

    def f(m):
        werte.append("Q7%sQ" % m.group(1))
        return werte[-1]
    return re.sub(r"\{(\w+)\}", f, muster), werte


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    print("1. Tabelle")
    r = PS.pruefen()
    n = len(r["alle"])
    for l in PS.SPR:
        da = n - len(r["fehlt"][l])
        print("  %s: %d von %d Mustern (%.1f %%)" % (l, da, n, 100.0 * da / n))
    for k in r["fehlt"]["de"][:20]:
        print("  HINWEIS ohne Übersetzung, erscheint im Original: %s  [%s]" % (k, r["alle"][k]))
    ok(not r["fehler"], "keine kaputte Übersetzung (Platzhalter, Aufbau) %s" % r["fehler"][:5])
    ok(len(r["fehlt"]["de"]) < 0.1 * n, "Deutsch: Tabelle da")

    ns = laden(a.datei or neueste())
    g = ns
    prt, CFG, STATE = g["prt_text"], g["CFG"], g["STATE"]
    print("2. Jedes Muster mit Werten")
    for l in PS.SPR:
        rest, weg, leer = [], [], []
        for k in r["sammler"].muster:
            if not (r["tab"].get(k) or [""] * 4)[PS.SPR.index(l)]:
                continue
            s, werte = einsetzen(k)
            t = prt(s, l)
            if t is None:
                leer.append(k)
            elif re.search(r"\{\w+\}", t):
                rest.append((k, t))
            elif any(w not in t for w in werte):
                weg.append((k, t))
        ok(not rest and not weg and not leer, "%s: jede Zeile übersetzt, alle Werte da %s" % (l, (rest + weg + leer)[:3]))

    print("3. Beispiele")
    for s, t in (("Armed in 30 s", "Schutz schaltet in 30 s ein"), ("Patrol switched OFF (web)", "Patrouille AUSGESCHALTET (Web)"),
                 ("Camera picture: turned 180°, mirrored", "Kamerabild: um 180° gedreht, gespiegelt"),
                 ("Night report sent (by hand): all quiet", "Nachtbericht gesendet (von Hand): all quiet"),
                 ("Test of all channels: ntfy ok, E-mail FAILED", "Test aller Kanäle: ntfy ok, E-mail FEHLGESCHLAGEN"),
                 ("Recording started: rec_1.mp4 (15 fps, x264, 20 pre-roll frames)", "Aufnahme gestartet: rec_1.mp4 (15 Bilder/s, x264, 20 Bilder Vorlauf)"),
                 ("Button «Schutz» short press (GPIO 12): -> Watchful", "Taste «Schutz» gedrückt, kurz (GPIO 12): → Wachsam"),
                 ("Status: armed · CPU 12% 45°C · 15 FPS · camera connected · internet ok · 900 MB free · persons today 2",
                  "Status: Schutz an · CPU 12% 45°C · 15 FPS · Kamera verbunden · Internet ok · 900 MB frei · Personen heute 2"),
                 ("🦊 Fox at Zelt", "🦊 Fuchs beim Zelt"),
                 ("QR card «off» is revoked - ignored", "QR-Karte «off» ist gesperrt – ignoriert"),
                 ("sent 12:30:00 (HTTP 200)", "gesendet 12:30:00 (HTTP 200)"), ("paused (push pause)", "pausiert (Push-Pause)"),
                 ("error: no internet (simulator)", "Fehler: kein Internet (Simulator)")):
        ok(prt(s, "de") == t, "%s -> %s" % (s[:60], prt(s, "de")))
    for s in ("Anna: Empfindlichkeit 5 → 7", "something new without a translation 12", "<img src=x onerror=alert(1)>"):
        ok(prt(s, "de") is None and g["log_text_show"](s, "de") == s, "bleibt im Original: " + s)
    ok(prt("Armed", "en") is None, "Englisch = Original")

    print("4. /api/log, /api/state")
    CFG.update(lang="de", https_extra=False)
    zeilen = [("sys", "Patrol switched OFF (web)"), ("web", "Digital backpack: Anna deleted «off» (from Ben)"), ("person", "Person crossed the line «Weg»"),
              ("sys", "something new without a translation 12"), ("web", "Feedback: <b>x</b> refused (y) - tried again later")]
    for k, t in zeilen:
        g["log_event"](k, t)
    datei = g["LOG_FILE"]
    vor = open(datei, "rb").read()
    c = klient(g)
    e = {"environ_base": {"REMOTE_ADDR": "127.0.0.1"}}
    j = c.get("/api/log?limit=300&lang=de", **e).get_json()
    je = {x["text"]: x for x in j["lines"]}
    ok(all(t in je for _k, t in zeilen), "«text» ist immer das Original")
    ok(je[zeilen[0][1]].get("tr") == "Patrouille AUSGESCHALTET (Web)" and je[zeilen[1][1]].get("tr") == "Digitaler Rucksack: Anna hat «off» gelöscht (von Ben)",
       "«tr» = Deutsch, Namen bleiben")
    ok("tr" not in je[zeilen[3][1]], "neuer Text ohne Übersetzung: kein «tr», kein Fehler")
    ok(je[zeilen[4][1]]["tr"].count("<b>x</b>") == 1, "fremder Text unverändert (die Seite setzt ihn als Text ein)")
    ok(not any("tr" in x for x in c.get("/api/log?limit=300", **e).get_json()["lines"]), "ohne ?lang= wie bisher")
    ok(c.get("/api/log?limit=300&lang=fr", **e).get_json()["lines"][-1].get("tr") != "", "Französisch geht")
    such = lambda q, **kw: [x["text"] for x in c.get("/api/log?" + "&".join("%s=%s" % i for i in dict(kw, q=q, limit=300, lang="de").items()), **e).get_json()["lines"]]
    ok(such("patrouille ausgeschaltet") == [zeilen[0][1]] and zeilen[0][1] in such("patrol switched"), "Suche findet deutsch und englisch")
    ok(such("rucksack", kind="web") == [zeilen[1][1]] and such("rucksack", kind="sys") == [], "Suche + Filter nach Art")
    ok(zeilen[2][1] in such("linie", kind="important") and zeilen[0][1] not in such("patrouille", kind="important"), "«Nur Wichtiges» wertet das Original aus")
    STATE["notify_status"] = "quiet hours"
    s = c.get("/api/state?lang=de", **e).get_json()["state"]
    ok(s["notify_status"] == "quiet hours" and s["notify_status_txt"] == "Ruhezeit", "letzter Push-Grund: %s / %s" % (s["notify_status"], s["notify_status_txt"]))

    print("5. Gespeichert bleibt das Original")
    nach = open(datei, "rb").read()
    ok(nach.startswith(vor) and not re.search("Patrouille|Rucksack", nach.decode()), "Datei unverändert englisch")
    ok(c.get("/api/log/file/motionwatch.log", **e).data == open(datei, "rb").read(), "Herunterladen = Datei")
    ok(any(x["text"] == zeilen[0][1] for x in STATE["events"]), "STATE[events] unverändert")
    hk, g["LOG_TEXT_HOOKS"][:] = list(g["LOG_TEXT_HOOKS"]), []
    j = c.get("/api/log?limit=300&lang=de", **e).get_json()["lines"]
    ok(j and not any("tr" in x for x in j) and g["log_text_show"]("Armed in 30 s", "de") == "Armed in 30 s", "ohne Zusatz-ZIP: Original, kein Fehler")
    g["LOG_TEXT_HOOKS"][:] = hk

    print("6. Seite")
    q = g["LOG_PAGE"]
    ok('el("span", "tx", x.tr || x.text)' in q and 'el("span", "orig", x.text)' in q and "innerHTML" not in q.split("async function load()")[1].split("(async")[0],
       "nur als Text eingesetzt")
    ok(all(g["TRX"][l].get("Tap an entry: original (English), as in the file") for l in ("fr", "it", "rm")), "Hinweis in allen Sprachen")

    print("7. Tempo")
    import random
    rnd = random.Random(5)
    ks = list(r["sammler"].muster)
    L = [re.sub(r"\{\w+\}", lambda m: str(rnd.randint(0, 99999)), rnd.choice(ks)) for _ in range(5000)]
    g["prt_index"]("de"); g["PRT"]["cache"].clear()
    t0 = time.process_time(); [prt(x, "de") for x in L]; dt = time.process_time() - t0
    print("  5000 verschiedene Zeilen: %.2f s Rechenzeit (%.0f µs pro Zeile)" % (dt, dt / 5000 * 1e6))
    ok(dt < 3.0, "schnell genug")
    print("\n%s" % ("ALLES OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


def klient(g):
    """Flask-Testclient der Webseite, ohne Passwort, ohne offenen Port"""
    ws = g["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    return ws.app.test_client()


if __name__ == "__main__":
    sys.exit(main())
