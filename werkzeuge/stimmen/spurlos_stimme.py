#!/usr/bin/env python3
"""Stimme des Spielleiters «Funzel» im Spiel «Spurlos» (Besitzer 30.12.2026, Freigabe moveeye-5): fertig aufgenommene Sätze, ohne Internet im Spiel.
Die Sätze stehen im Spiel selbst (games/spurlos/index.html, <script id="saetze">): Schlüssel -> Text, daraus wird stimme/<schlüssel>.mp3.
Nur feste Sätze, nie Namen von Spielern. Stimme: Piper «thorsten» (CC0), umgeformt (wie proben_figuren.py). MP3, weil ältere iPads kein Ogg spielen.

  python3 werkzeuge/stimmen/spurlos_stimme.py <out>        aufnehmen (läuft auf GitHub: Workflow «Spurlos-Stimme»; braucht piper, ffmpeg, Internet)
  python3 werkzeuge/stimmen/spurlos_stimme.py --pruefen    jeder Satz hat seine Datei, der Text ist seit der Aufnahme gleich, keine Datei zu viel
"""
import hashlib
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
SPIEL = os.path.join(os.path.dirname(os.path.dirname(HIER)), "games", "spurlos")
AUS = {"Handy": "Händi", "Fuss": "Fuß", "weiss": "weiß", "heisst": "heißt"}                                      # Sprechfassung: so liest die Stimme das Wort richtig


def saetze():
    t = open(os.path.join(SPIEL, "index.html"), encoding="utf-8").read()
    return json.loads(re.search(r'<script type="application/json" id="saetze">(.*?)</script>', t, re.S).group(1))


def kurz(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def pruefen():
    S, d, f = saetze(), os.path.join(SPIEL, "stimme"), []
    try:
        L = json.load(open(os.path.join(d, "liste.json"), encoding="utf-8"))
    except (OSError, ValueError):
        L = {}
    for k, t in S.items():
        if not os.path.exists(os.path.join(d, k + ".mp3")):
            f.append("%s: keine Aufnahme" % k)
        elif L.get(k) != kurz(t):
            f.append("%s: Text geändert, Aufnahme alt" % k)
    f += ["%s: Datei ohne Satz" % n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.endswith(".mp3") and n[:-4] not in S]
    return f


def aufnehmen(out):
    sys.path.insert(0, HIER)
    import proben_figuren as p
    tmp = os.path.abspath("stimmen_tmp")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    p.karte("thorsten", out)
    S = saetze()

    def rede(t):
        for a, b in AUS.items():
            t = t.replace(a, b)
        return t
    p.sprechen("thorsten", [{"text": rede(t), "output_file": os.path.join(tmp, k + ".wav")} for k, t in S.items()], tmp, 1.12, 0.45)
    hoer, gehoert = p.hoerer(), {}
    filt = p.koerper(1.10, 1.28) + "," + p.LAUT
    for k in S:
        z = os.path.join(out, k + ".mp3")
        p.ffmpeg(os.path.join(tmp, k + ".wav"), z, filt, ["-c:a", "libmp3lame", "-b:a", "48k"])
        gehoert[k] = [S[k], hoer(z)]
        print(k, gehoert[k], flush=True)
    json.dump({k: kurz(t) for k, t in S.items()}, open(os.path.join(out, "liste.json"), "w", encoding="utf-8"), indent=1)
    json.dump(gehoert, open(os.path.join(out, "gehoert.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if "--pruefen" in sys.argv:
        r = pruefen()
        print("\n".join(r) or "Spurlos-Stimme OK (%d Sätze)" % len(saetze()))
        sys.exit(1 if r else 0)
    aufnehmen(sys.argv[1])
