#!/usr/bin/env python3
"""Alle Sätze der Hauptfigur, von Toni, Blinki und den bisher stummen von Lia sprechen (Besitzer 23.12.2026, «Alle sprechen»).
Läuft auf GitHub (Workflow «Sim-Pakete», auftrag=stimmproben → proben.py → SCHRITT «sprechen»): jeder Satz wird zurückerkannt
(faster-whisper); versteht der Computer weniger als GUT, spricht Piper ihn neu, höchstens NOCHMAL Mal, die beste Fassung bleibt.
Ergebnis: <key>.ogg + protokoll.json. Lokal einsetzen: python3 werkzeuge/stimmen/sprechen.py --einsetzen <ordner> [<ordner> …]"""
import difflib
import json
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liste  # noqa: E402
import proben_figuren as pf  # noqa: E402

TEIL = ["figur_w", "figur_m"]          # welche Stimmen dieser Lauf spricht (ein Lauf hat 40 Min.)
NUR = """0dbbe5446913 10bde7a9ce0b 185669309d43 1d5d2143163e 20389fccb154 2c205f55f2b0 350cbfa8283b 380a96ebbbfe 4c6f69e69cab 6284dcec93fe 7741d1dd1276 774402bf11c3 7ceffb1e01cc 7ee49d25fa44 86089e68cc10 89613ce3561b 8b6d1851781f 8b7ca1f3ef18 8d081af1fccd 8d8b73051a8e 8ef6c78c2ce6 8f569bf02025 943ac3782a8e 970ee62a9928 aeb6d0d4f9c4 aec46aa6c5bb b03e9a471e98 c06ff186cdc7 cf08efdaff4b d8f5328f232b e29a13a1c7ab e69e2bbd1c04 edc3153f3cc8 ef4c689efbe4 f24fe7c394d5""".split()   # dazu diese Schlüssel nochmals (Nachlauf)
GUT = 0.93
NOCHMAL = 4
BIS_S = 30 * 60
# Auswahl des Besitzers: Frau C, Mann B, Toni A, Blinki A; Lia wie bisher
WIE = {"figur_w": ("thorsten", None, 0.97, pf.koerper(1.14, 1.55)), "figur_m": ("thorsten", None, 0.95, pf.koerper(1.13, 1.35)),
       "toni": ("emotional", 4, 1.05, pf.koerper(0.93, 1.12)), "blinki": ("emotional", 4, 1.0, pf.hoch(1.4) + "," + pf.FUNK),
       "lia": ("kerstin", None, 1.0, "")}
# Stille am Anfang und Schluss weg (0,08 s bleiben), dann auf den Pegel der bisherigen Stimmen
STILLE = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse," \
         "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse"
EINER = "null ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
ZEHNER = "- - zwanzig dreissig vierzig fünfzig sechzig siebzig achtzig neunzig".split()


def zahl(m):
    n = int(m.group(0))
    if n < 20:
        return {1: "eins"}.get(n, EINER[n])
    if n < 100:
        return (EINER[n % 10] + "und" if n % 10 else "") + ZEHNER[n // 10]
    return m.group(0)


def norm(s):
    s = re.sub(r"\d+", zahl, (s or "").lower().replace("%", " prozent").replace("+", " plus "))
    for a, b in (("ß", "ss"), ("tony", "toni"), ("maggi ", "maggie "), ("meggie", "maggie"), ("lea", "lia"), ("lya", "lia"), ("muhv ai", "moveeye"),
                 ("move eye", "moveeye"), ("kulwahr", "couloir"), ("tihm", "team"), ("ehfeu", "efeu"), (" ge ", " g "), (" te", " t")):
        s = s.replace(a, b)
    return re.sub(r"[^a-zäöü]", "", s)


def treffer(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b), autojunk=False).ratio()


def hoer_start():
    global hoer
    hoer = pf.hoerer(2)


def hoer_eins(a):
    return hoer(a)


def sprechen(out, tmp):
    t0 = time.time()
    offen = [a for a in liste.auftraege() if a["key"] in NUR or a["stimme"] in TEIL]
    print("Aufträge: %d" % len(offen), flush=True)
    pf.hoerer(1)                                               # einmal vorher laden (Modell im Zwischenspeicher)
    pool = multiprocessing.get_context("spawn").Pool(2, hoer_start)
    beste = {}
    for runde in range(1 + NOCHMAL):
        if not offen or time.time() - t0 > BIS_S:
            break
        for st in sorted({a["stimme"] for a in offen}):
            modell, nr, tempo, filt = WIE[st]
            z = []
            for a in (a for a in offen if a["stimme"] == st):
                e = {"text": a["sprich"], "output_file": os.path.join(tmp, a["key"] + ".wav")}
                if nr is not None:
                    e["speaker_id"] = nr
                z.append(e)
            pf.sprechen(modell, z, tmp, tempo * (1.0 + 0.04 * min(runde, 3)), 0.3)
            for a in (a for a in offen if a["stimme"] == st):
                pf.ffmpeg(os.path.join(tmp, a["key"] + ".wav"), os.path.join(tmp, "%s_%d.ogg" % (a["key"], runde)),
                          ",".join(x for x in (filt, STILLE, pf.LAUT) if x), pf.OGG)
        dat = [os.path.join(tmp, "%s_%d.ogg" % (a["key"], runde)) for a in offen]
        for a, d, g in zip(offen, dat, pool.map(hoer_eins, dat, chunksize=4)):
            p = treffer(a["sprich"], g)
            if a["key"] not in beste or p > beste[a["key"]]["treffer"]:
                shutil.copy(d, os.path.join(out, a["key"] + ".ogg"))
                beste[a["key"]] = dict(a, gehoert=g, treffer=round(p, 3), runde=runde)
        offen = [a for a in offen if beste[a["key"]]["treffer"] < GUT]
        print("Runde %d: noch %d unter %.2f, %d s" % (runde, len(offen), GUT, time.time() - t0), flush=True)
    json.dump(beste, open(os.path.join(out, "protokoll.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def einsetzen(ordner):
    """aus den Läufen je Satz die am besten verstandene Datei mit der jetzigen Sprechfassung nach klang/stimmen/ und in
    stimmen.json («figuren», «muster»); «zeilen» (die bisherigen Stimmen) bleibt, wie es ist"""
    ziel = os.path.join(liste.R, "simulator3d", "klang", "stimmen")
    p = os.path.join(ziel, "stimmen.json")
    j = json.load(open(p, encoding="utf-8"))
    laeufe = [(o, json.load(open(os.path.join(o, "protokoll.json"), encoding="utf-8"))) for o in ordner]
    schwach = []
    for a in liste.auftraege():
        k = a["key"]
        L = [(P[k]["sprich"] == a["sprich"], P[k]["treffer"], o) for o, P in laeufe if k in P]
        if not L:
            continue
        gleich, tr, o = max(L)
        if not gleich or tr < 0.85:
            schwach.append((tr, a["stimme"], k, a["sprich"], [P[k]["gehoert"] for q, P in laeufe if q == o][0]))
        shutil.copy(os.path.join(o, k + ".ogg"), os.path.join(ziel, k + ".ogg"))
        if a["muster"]:
            M = j.setdefault("muster", {}).setdefault(a["stimme"], [])
            M[:] = [m for m in M if m[:2] != a["muster"]] + [a["muster"] + [k + ".ogg"]]
        else:
            j.setdefault("figuren", {}).setdefault(a["stimme"], {})[a["text"]] = k + ".ogg"
        j["stimmen"][a["stimme"]] = pf.HF + pf.MODELLE[WIE[a["stimme"]][0]]
    json.dump(j, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in sorted(schwach):
        print("schwach %.2f %s %s | %s | %s" % x)
    liste.behalten()


if __name__ == "__main__":
    einsetzen(sys.argv[2:])
