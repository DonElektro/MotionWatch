#!/usr/bin/env python3
"""Hilfsskript des Auftrags menue-fenster-b: das Pi-Fenster mit dem Ersatz-tkinter (lupe_test FAKE_TK) - jede Zeile der
Einstellungen (Einfach und Experte) einmal aufbauen; zeigt Fehler pro Zeile, die Unterabschnitte «Name ▸» und die Karten."""
import glob
import os
import re
import shutil
import sys
import tempfile
import traceback
import types

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
datei = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
src = open(os.path.join(REPO, "werkzeuge", "lupe_test.py"), encoding="utf-8").read()
exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})
home = tempfile.mkdtemp(prefix="mw_mf_tk_")
os.environ["MOTIONWATCH_HOME"] = home
ns = {"__name__": "mw_mf_tk", "__file__": datei}
fehler = []
try:
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["log_event"] = lambda *a, **k: None
    ns["save_settings"] = lambda *a, **k: None
    App, CFG, tkm = ns["App"], ns["CFG"], sys.modules["tkinter"]
    W = tkm.Button.__mro__[1]
    print("GUI_OK", ns["GUI_OK"], "· _tk_groups_view", App._tk_groups_view is ns["_mf_groups_view"])
    a = object.__new__(App)
    a.root = tkm.Frame(); a.tab = "settings"; a.open_secs = set(); a.vars = {}; a.value_labels = {}; a.status_labels = {}
    a._g2_q = lambda *x, **k: None; a._open_page = lambda p: opened.append(p); a._set = lambda k, v: CFG.__setitem__(k, v)
    a.watch = types.SimpleNamespace(notifier=types.SimpleNamespace(test=lambda *x: None), timelapse=types.SimpleNamespace(request_now=None),
                                    tuner=types.SimpleNamespace(reset=None), frame_out=None)
    opened, rec = [], []
    _fold0 = ns["_menu_tk_fold"]
    ns["_menu_tk_fold"] = lambda *x, **k: (rec.append("%s(%s)" % (x[2], x[3])), _fold0(*x, **k))[1]
    for simple in (True, False):
        ns["_G2_SIMPLE"].v = simple
        G = ns["mf_groups"]("settings", [])
        print("\n== %s: %d Gruppen, %d Zeilen" % ("Einfach" if simple else "Experte", len(G), sum(len(g[2]) for g in G)))
        for gid, name, secs in G:
            print("  %-8s %-26s %s" % (gid, ns["tr"](name, "de"), ", ".join(ns["ms_tk_title"](s) for s in secs)))
        for gid, name, secs in G:
            for s in secs:
                W.made.clear()
                try:
                    a._build_section(s, tkm.Frame())
                except Exception as e:
                    fehler.append((simple, s, repr(e)))
                    if s.startswith(("z:", "_")) or "sub" in traceback.format_exc():
                        traceback.print_exc()
                folds = list(rec); rec.clear()
                if folds or s.startswith(("z:", "_", "@")) or s == "applehome" or s == "AI detection":
                    print("    %-28s Faltungen: %s" % (s, folds))
    print("\nFehler beim Aufbau (meist fehlende Teile des Ersatz-Fensters):")
    for f in fehler:
        print("  ", f)
    print("Browser-Links:", sorted(set(opened)))
finally:
    shutil.rmtree(home, ignore_errors=True)
