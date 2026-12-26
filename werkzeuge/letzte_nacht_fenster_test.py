#!/usr/bin/env python3
"""Test «Letzte Nacht» im Pi-Fenster (Teil 639zzzzzzzzzzzzzzxb; Besitzer 25.12.2026 12:18, Codewort: Web und Fenster).

  python3 werkzeuge/letzte_nacht_fenster_test.py [--datei X.py] [--bilder ORDNER]

Echtes tkinter unter Xvfb (ohne tkinter / Xvfb: übersprungen, letzte_nacht_selftest prüft Sätze und Symbole trotzdem). Reiter «Verlauf» in den drei
Stilen, hell und dunkel, 1360 × 900 und 1024 × 600: Titel und ×, Satz, Bild, Band, drei Felder, sechs Wege; ein Tipp ruft genau seinen Weg, Ziehen
rollt und löst nichts aus; «Protokoll» zeigt das bisherige «Verlauf» mit allen alten Knöpfen und «🌙 Letzte Nacht» zurück; × führt auf Live;
Alarm mit «Aufnahme ansehen», Tagebuch aus mit «Tagebuch einschalten», ohne Bild das Feld mit Symbol; Nachtbericht mit ×; fünf Sprachen."""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def innen(datei, bilder):
    from unittest.mock import MagicMock
    tmp = os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_nachtfenster_")
    sys.argv = [datei]
    ns = {"__name__": "mw_nachtfenster", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    App, CFG, C = ns["App"], ns["CFG"], ns["C"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    ns["log_event"] = lambda *a, **k: None
    CFG["lang"] = "de"; CFG["ui_simple"] = False; CFG["news_popup"] = False
    App._update_video = App._update_state = App._news = lambda *a, **k: None
    bild = os.path.join(tmp, "nacht.png"); b = ns["np"].full((180, 320, 3), 50, ns["np"].uint8); ns["cv2"].rectangle(b, (120, 80), (220, 160), (80, 200, 255), 2); ns["cv2"].imwrite(bild, b)
    band = {"prot": [[0.188, 1.0]], "off": [], "now": None, "dots": [{"x": 0.6545, "k": "animal", "t": "03:12", "n": "Fuchs"}],
            "ticks": [{"x": x, "h": h} for x, h in ((0, "20"), (.1818, "22"), (.3636, "00"), (.5455, "02"), (.7273, "04"), (1, "07"))]}
    fuchs = {"ok": True, "part": False, "night": "Donnerstag auf Freitag", "span": "20 bis 07 Uhr", "pic": {"file": bild, "src": "", "t": "03:12", "alarm": False}, "rec": None, "admin": True, "alarms": 0,
             "st": {"kind": "quiet", "icon": "ok", "tone": "grn", "title": "Ruhige Nacht, ein Fuchs um 03:12", "sub": "Schutz war an von 22:04 bis 07:00.", "more": ""}, "bat": [86, 71], "temp": 8, "band": band,
             "tiles": {"report": "kam um 07:00", "diary": "1 Tier", "tl": "alles der Reihe nach", "log": "alle Einträge", "msgs": "Meldungen aufs Handy", "rec": "1 Video"}, "report": "Fuchs 1× (03:12)"}
    alarm = dict(fuchs, alarms=1, rec={"href": "/recordings?open=person_x.mp4&day=2026-12-25"}, pic=dict(fuchs["pic"], alarm=True, t="02:41"),
                 st={"kind": "alarm", "icon": "alarm", "tone": "red", "title": "Alarm um 02:41, eine Person", "sub": "9 s im Bild. Nachricht gesendet."}, band=dict(band, dots=[{"x": .607, "k": "alarm", "t": "02:41", "n": "Alarm"}]))
    aus = dict(fuchs, pic=None, st={"kind": "off", "icon": "power", "tone": "org", "title": "MoveEye war 1 h 20 min aus", "sub": "01:30 bis 02:50, Strom weg oder Absturz. Was da war, fehlt. Sonst ruhig, ein Fuchs um 03:12."},
               band=dict(band, prot=[[.188, .5], [.621, 1]], off=[[.5, .621]]))
    tag = dict(fuchs, pic=None, bat=None, temp=None, st={"kind": "nodata", "icon": "diary", "tone": "gry", "title": "Keine Angaben zu dieser Nacht", "sub": "Das Tagebuch ist aus. Darum weiss MoveEye nicht, wer da war.", "diary": True})
    echt = ns["ln_build"]; fall = {"d": fuchs}
    ns["ln_build"] = lambda **k: fall["d"]
    ns["apply_theme"]()
    app = App(MagicMock(), web=MagicMock()); root = app.root; root.geometry("1360x900+0+0")
    fehler, gerufen = [], []
    app._open_page = lambda p: gerufen.append(p); app._messages_win = lambda: gerufen.append("msgs"); ns["tk_timeline_win"] = lambda a: gerufen.append("tl")

    def up(n=4):
        for _ in range(n):
            root.update(); root.update_idletasks(); time.sleep(0.05)

    def ok(x, was):
        print(("ok   " if x else "FEHLER ") + was, flush=True)
        if not x:
            fehler.append(was)

    def warten(n=60):
        for _ in range(n):
            up(1)
            if getattr(app, "_ln_tk", None) and app._ln_tk["teile"].get("felder"):
                break
        up(4); return app._ln_tk["teile"]

    def tipp(w, dy=0):
        w.event_generate("<ButtonPress-1>", x=8, y=8); w.event_generate("<B1-Motion>", x=8, y=8 + dy, state=0x100) if dy else None
        w.event_generate("<ButtonRelease-1>", x=8, y=8 + dy, state=0x100); up(2)

    def foto(name):
        if bilder:
            os.makedirs(bilder, exist_ok=True); up(4); subprocess.run(["import", "-window", "root", os.path.join(bilder, name + ".png")], check=False)

    def auf(stil, th, d, geo="1360x900", lang="de"):
        CFG["web_ui"] = dict(CFG.get("web_ui") or {}, **{"mw-stil": stil}); CFG["theme"] = th; CFG["lang"] = lang; fall["d"] = d
        root.geometry(geo + "+0+0"); up(2); ns["apply_theme"](); app._ln_log = False; app.tab = "history"; app._rebuild(); return warten()
    for stil in ("classic", "apple", "kacheln"):
        for th in ("light", "dark"):
            for geo in ("1360x900", "1024x600"):
                wo = "%s %s %s: " % (stil, th, geo); T = auf(stil, th, fuchs, geo); cv = app.side_canvas
                ok(T["titel"].cget("text") == fuchs["st"]["title"] and "bild" in T and [w.cget("text") for _n, w in T["zahlen"]] == ["0", "86 → 71 %", "8 °C"], wo + "Satz, Bild, drei Felder")
                ok(list(T["felder"]) == ["report", "diary", "tl", "log", "msgs", "rec"] and all(q.winfo_height() >= 44 and t.winfo_reqwidth() <= t.winfo_width() and u.winfo_reqwidth() <= u.winfo_width() for q, t, u, _c in T["felder"].values()),
                   wo + "sechs Wege, Texte ganz sichtbar")
                ok(max(q.winfo_rootx() + q.winfo_width() for q, *_r in T["felder"].values()) <= cv.winfo_rootx() + cv.winfo_width(), wo + "nichts ragt hinaus")
                ok([T["band"].itemcget(i, "text") for i in T["band"].find_withtag("wort")] == ["03:12 Fuchs"], wo + "Band beschriftet")
                foto("nacht_%s_%s_%s" % (stil, th, geo))
        for n, d in (("alarm", alarm), ("aus", aus), ("tagebuch", tag)):
            T = auf(stil, "light", d); foto("nacht_%s_%s" % (stil, n)); wo = "%s, %s: " % (stil, n)
            ok(T["titel"].cget("text") == d["st"]["title"] and T["sub"].cget("text") == d["st"]["sub"] and T["sub"].winfo_reqwidth() <= T["sub"].winfo_width(), wo + "Feld mit Symbol und Satz")
            if n == "alarm":
                gerufen.clear(); tipp(T["rec"]); ok(gerufen == [alarm["rec"]["href"]], wo + "«Aufnahme ansehen» öffnet die Aufnahme (%s)" % gerufen)
            if n == "aus":
                ok(T["band"].find_withtag("off") and len(T["band"].find_withtag("prot")) == 2, wo + "Lücke im Band")
            if n == "tagebuch":
                CFG["diary_on"] = False; tipp(T["diary"]); ok(CFG["diary_on"] is True and len(T["zahlen"]) <= 1, wo + "«Tagebuch einschalten» schaltet ein; ohne Daten kein Akku, keine Temperatur")
    T = auf("kacheln", "light", fuchs, "1024x600"); cv = app.side_canvas
    for n, w in (("diary", "/diary"), ("tl", "tl"), ("msgs", "msgs"), ("rec", "/recordings")):
        cv.yview_moveto(1.0); up(2); gerufen.clear(); tipp(T["felder"][n][1]); ok(gerufen == [w], "ein Tipp auf «%s» ruft genau seinen Weg (%s)" % (n, gerufen))
    cv.yview_moveto(0); up(2); gerufen.clear(); tipp(T["felder"]["rec"][0], -150); ok(cv.yview()[0] > 0 and not gerufen, "Ziehen rollt und löst nichts aus")
    cv.yview_moveto(0); up(1); T["felder"]["rec"][0].event_generate("<Button-5>", x=5, y=5); up(2); ok(cv.yview()[0] > 0, "Rollen mit dem Maus-Rad")
    tipp(T["felder"]["report"][1]); r = app._ln_rep; ok(r.winfo_exists(), "Nachtbericht geht auf"); foto("nacht_bericht")
    x = [w for w in r.winfo_children()[0].winfo_children()[0].winfo_children() if w.cget("image")][0]; x.event_generate("<Button-1>", x=3, y=3); up(2); ok(not r.winfo_exists(), "× schliesst den Nachtbericht")
    tipp(T["felder"]["log"][1]); up(4); ok(app.log is not None and app.log.winfo_exists(), "«Protokoll» zeigt das bisherige «Verlauf»"); foto("nacht_protokoll")

    def alle(w):
        return [w] + [y for c in w.winfo_children() for y in alle(c)]
    kn = [w._fb for w in alle(app.left_f) if hasattr(w, "_fb")]; tx = [k[0] for k in kn]
    ok([t.split(" ", 1)[1] for t in tx[:4]] == [ns["tr"](k) for k in ("Last night", "Recordings", "Diary", "Messages")], "alle bisherigen Knöpfe da, «Letzte Nacht» dazu (%s)" % tx)
    kn[0][1](); warten(); ok(app._ln_tk["teile"].get("felder") and app.log is None, "zurück zu «Letzte Nacht»")
    app._ln_log = True; app._rebuild(); up(3); app._tab("live"); up(4); app._tab("history"); T = warten(); ok("felder" in T, "der Reiter beginnt immer mit «Letzte Nacht»")
    app._ln_tk["x"].event_generate("<Button-1>", x=20, y=20); up(6); ok(app.tab == "live", "× führt auf Live")
    ns["ln_build"] = echt
    for L in ("en", "fr", "it", "rm", "de"):                      # the real data function, an empty device
        T = auf("kacheln", "dark", None, "1024x600", L); eng = [n for n, (q, t, u, _c) in T["felder"].items() if t.winfo_reqwidth() > t.winfo_width() or u.winfo_reqwidth() > u.winfo_width()]
        ok(T["titel"].cget("text") and not eng, "%s: echte Daten, «%s», passt %s" % (L, T["titel"].cget("text"), eng))
    app._tab("live"); up(2)
    shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("ROT: %d" % len(fehler) if fehler else "GRÜN")); return 1 if fehler else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args(); datei = os.path.abspath(a.datei) if a.datei else neueste()
    if a.innen:
        rc = innen(datei, a.bilder); sys.stdout.flush(); os._exit(rc)
    try:
        import tkinter  # noqa
    except ImportError:
        print("übersprungen: kein tkinter"); return 0
    if not shutil.which("xvfb-run"):
        print("übersprungen: kein Xvfb"); return 0
    print("Letzte Nacht im Fenster mit %s" % os.path.basename(datei), flush=True)
    return subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1360x900x24", sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei] + (["--bilder", os.path.abspath(a.bilder)] if a.bilder else []), timeout=600).returncode


if __name__ == "__main__":
    sys.exit(main())
