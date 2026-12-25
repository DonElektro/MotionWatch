#!/usr/bin/env python3
"""Test Stil «Kacheln» im Pi-Fenster (Teile 570, 639zzzg, 639zzzzzzzzzzzzzy; Besitzer 25.12.2026, 00:17 / 00:20, Codewort).

Entscheide: drei Stile, sichtbar «Klassisch» / «Liste» (intern «apple») / «Kacheln»; ab Werk Klassisch; Kacheln = deckende runde Felder,
Menüs als Felder in zwei oder mehr Spalten, hell und dunkel; kein Menüpunkt geht verloren, Reihenfolge bleibt; Tippflächen ab 44 px.

  python3 werkzeuge/kacheln_fenster_test.py [--datei X.py] [--bilder ORDNER]

Echtes tkinter unter Xvfb (ohne tkinter / Xvfb: übersprungen, der Selbsttest tkap_selftest prüft Farben, Namen und Kontrast trotzdem):
  1. ab Werk Klassisch, nichts rund; ☰ «✨ Stil» schaltet Klassisch → Liste → Kacheln → Klassisch, mit den drei Namen
  2. Kacheln dunkel und hell: Farben, runde Felder, dieselben Themen in derselben Reihenfolge wie in Klassisch, in ≥ 2 Spalten,
     jede Kachel ≥ 44 px und im Fenster; Klick öffnet das Thema, «‹ Zurück» bringt alle Felder wieder; jeder Reiter lässt sich bauen
  3. zurück in Klassisch: keine Eckbilder mehr, die Knöpfe haben wieder ihr altes Layout
"""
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
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_klick_")
    sys.argv = [datei]
    ns = {"__name__": "mw_klick", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    App, CFG, C = ns["App"], ns["CFG"], ns["C"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    ns["log_event"] = lambda *a, **k: None
    CFG["lang"] = "de"; CFG["ui_simple"] = False; CFG["news_popup"] = False
    App._update_video = App._update_state = App._news = lambda *a, **k: None
    ns["apply_theme"]()
    app = App(MagicMock(), web=MagicMock()); root = app.root; root.geometry("1360x900+0+0")
    from tkinter import ttk
    def up(n=4):
        for _ in range(n): root.update(); root.update_idletasks(); time.sleep(0.05)
    def ecken(w, acc=0):
        n = 1 if getattr(w, "_ka_ecken", None) else 0
        for c in w.winfo_children(): n += ecken(c)
        return n
    fehler = []
    def ok(b, was):
        print(("ok   " if b else "FEHLER ") + was); (None if b else fehler.append(was))
    lay0 = ttk.Style(root).layout("TButton")
    up(); ok(ns["tk_stil"]() == "classic" and ecken(root) == 0, "ab Werk Klassisch, keine Eckbilder")
    app.tab = "settings"; app._ms_cur = None; app._rebuild(); up(6)
    themen0 = [r[0] for r in app._ms_rows]

    def bild(name):
        if bilder:
            os.makedirs(bilder, exist_ok=True); up(4)
            subprocess.run(["import", "-window", "root", os.path.join(bilder, name + ".png")], check=False)
    namen = []
    for i in range(3):
        row = ns["_ap_kopf_row"](app); namen.append(row[1]); row[2](); up(); app._rebuild(); up()
        ok(ns["tk_stil"]() == ("apple", "kacheln", "classic")[i], "☰ «%s» schaltet auf %s" % (row[1], ns["tk_stil"]()))
        if ns["tk_stil"]() == "kacheln":
            for th in ("dark", "light"):
                CFG["theme"] = th; ns["apply_theme"](); app.tab = "settings"; app._ms_cur = None; app._rebuild(); up(6)
                ok(C["bg"] == ns["TK_KA"][th]["bg"] and ecken(root) > 20, "Kacheln %s: Farben und runde Felder (%d)" % (th, ecken(root)))
                rows = list(app._ms_rows); ok(len(rows) > 20, "Kacheln %s: %d Themen als Felder" % (th, len(rows)))
                ok([r[0] for r in rows] == themen0, "Kacheln %s: dieselben Themen in derselben Reihenfolge wie Klassisch" % th)
                ok(all(r[1].master.winfo_class() == "Frame" and getattr(r[1].master, "_ka_ecken", None) for r in rows), "Kacheln %s: jedes Thema ein rundes Feld" % th)
                ok(all(r[1].master.cget("bg") == ns["TK_KA"][th]["panel"] for r in rows), "Kacheln %s: Felder deckend in der Feldfarbe" % th)
                bild("fenster_settings_" + ("hell" if th == "light" else "dunkel"))
                sec, st = rows[2]; kachel = st.master
                ok(kachel.winfo_height() >= 44 and kachel.winfo_width() >= 150, "Kachel %dx%d (Tippfläche ab 44)" % (kachel.winfo_width(), kachel.winfo_height()))
                sp = len({r[1].master.winfo_rootx() for r in rows}); ok(sp >= 2, "Felder in %d Spalten" % sp)
                ok(max(r[1].master.winfo_rootx() + r[1].master.winfo_width() for r in rows) <= root.winfo_width(), "keine Kachel ragt aus dem Fenster")
                kachel.event_generate("<Button-1>", x=5, y=5); up(6)
                ok(app._ms_cur == sec, "Klick auf Kachel öffnet «%s»" % sec)
                ok(ttk.Style(root).layout("TButton") != lay0, "runde Knöpfe aktiv")
                app._ms_back.invoke(); up(6); ok(app._ms_cur is None and len(app._ms_rows) == len(rows), "‹ Zurück: wieder alle Felder")
                for tab in [t for t, _ in app._tabs()]:
                    app.tab = tab; app._rebuild(); up(3)
                ok(True, "alle Reiter gebaut (%s)" % th)
            CFG["theme"] = "dark"; ns["apply_theme"](); app._rebuild(); up()
    ok(namen == ["Stil: Klassisch  →  Liste", "Stil: Liste  →  Kacheln", "Stil: Kacheln  →  Klassisch"], "die drei Namen: %s" % namen)
    for lang, want in (("fr", "Style: Classique  →  Liste"), ("it", "Stile: Classico  →  Elenco"), ("rm", "Stil: Classic  →  Glista"), ("en", "Style: Classic  →  List")):
        CFG["lang"] = lang
        ok(ns["_ap_kopf_row"](app)[1] == want, "%s: «%s»" % (lang, ns["_ap_kopf_row"](app)[1]))
        ok(ns["tr"]("Tiles") == {"fr": "Tuiles", "it": "Riquadri", "rm": "Quadrels", "en": "Tiles"}[lang], "%s: Kacheln = «%s»" % (lang, ns["tr"]("Tiles")))
    CFG["lang"] = "de"
    up(); app.tab = "settings"; app._rebuild(); up(6)
    ok(ecken(root) == 0 and ttk.Style(root).layout("TButton") == lay0 and "ka_an" not in C, "zurück in Klassisch: keine Eckbilder, Knöpfe wie vorher")
    return 1 if fehler else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.innen:
        return innen(datei, a.bilder)
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode or not (os.environ.get("DISPLAY") or shutil.which("Xvfb")):
        print("übersprungen: kein tkinter oder kein Xvfb"); return 0
    env, xv = dict(os.environ), None
    if not env.get("DISPLAY"):
        n = 60 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1360x900x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", a.bilder], env=env, timeout=420).returncode
    finally:
        if xv:
            xv.terminate()
    print("Kacheln im Pi-Fenster: " + ("in Ordnung" if rc == 0 else "FEHLER"))
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
