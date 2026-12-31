#!/usr/bin/env python3
"""Test «Kanex steuert MoveEye» am Pi (MoveEye Teil 639zzzzzzzzxu, Nr. moveeye-14) – an der gebauten Datei, eigener Datenordner.

Ohne echten Controller, 1 bis 7 ohne echtes Fenster: nachgestellter Ordner /sys/class/input, nachgestellte Ereignisse (pty + struct input_event, der
echte Lese-Faden), nachgemachtes bluetoothctl, ein kleiner Ersatz für tkinter mit Baum, Bindungen und Klicks.

  1. Selbsttest des Teils.
  2. Erkennen: Kanex, Xbox, HID-Controller ja; Tastatur, Maus, SpaceMouse, Touchscreen, Bewegungssensor / Touchpad des PS5-Controllers, Stift
     und «Gamepad» nur dem Namen nach: nie; ein PS5-Controller geht vor.
  3. Lese-Faden: neue Belegung (Foto, Mitte, Folgen, Video, Kopf, Kopf fein, Rad, ohne Richtung nichts), Ruhelage, Trigger, Not-Halt,
     Not-Aus mit Menu + B (1 s, darunter nichts, bei offenem Menü und Rad, lösen nie), alle Tasten und alle Felder bei Schutz an / aus -> Schutz unverändert; PS5-Controller: alte Belegung, neue wählbar; Spiel und «An PS5» gehen vor.
  4. Anlernen: Ruhelage zuerst, jede Taste, überspringen, doppelt, Abbruch, je Kennung, zurücksetzen; padpi_map bleibt.
  5. /api/padpi: nur Administrator; Koppeln mit mehreren Controllern (auswählen), Adresse nie in Antwort oder Protokoll.
  6. Fenster: Rahmen wandert, Reiter ohne «Schutz», Klick, Auswahlliste, Frage steht auf «Nein», Rückweg; Rad und Belegungsbild.
  7. Sperre: jeder Knopf aller Schutz-Abschnitte wird übersprungen, und auch erzwungen ändert keiner Schutz, Alarm oder Sirene.
  8. Echtes Fenster (tkinter unter Xvfb, 1280 × 800 und 800 × 480; sonst übersprungen): MoveEye als Demo, nachgestellte Ereignisse. Rad und Belegung
     nebeneinander, Texte ganz (5 Sprachen), Rahmen, Reiter, Seite und zurück, Listen, Regler, Fragen (eigene / vom Bildschirm), Datei- und PIN-Fenster,
     Anlernen, Not-Aus mit Anzeige, Lösen nie mit dem Controller; kein Tk-Aufruf aus dem Lese-Faden, keine Ausnahmen, Tempo des Rads;
     jeder echte Knopf der Schutz-Seiten übersprungen und erzwungen wirkungslos.

  python3 werkzeuge/kanex_pi_test.py [--datei webcam_bewegung_X_Y_Z.py] [--nur fenster] [--bilder ORDNER]
"""
import argparse
import base64
import json
import os
import queue
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import types

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import ausgelassen                                        # noqa: E402
from controller_pi_test import FEHLER, basic, neueste, ok, warte    # noqa: E402


# ---- ein kleiner Ersatz für tkinter: Baum, Bindungen, Klicks (kein Bild) ------------------------------------------------------------------------
class W:
    KL = "Frame"
    zeile = [0]

    def __init__(self, master=None, *a, **k):
        self.master, self.k, self.b, self.kinder, self.tot = master, dict(k), {}, [], False
        W.zeile[0] += 1
        self.y = W.zeile[0] * 30
        if master is not None:
            master.kinder.append(self)
        self.wert = 0

    @property
    def tk(self): return self._root().__dict__.setdefault("tcl", Tcl())
    def winfo_class(self): return self.KL
    def winfo_children(self): return list(self.kinder)
    def winfo_exists(self): return not self.tot
    def winfo_viewable(self): return not self.tot
    winfo_ismapped = winfo_viewable
    def winfo_rootx(self): return self.k.get("_x", 10)
    def winfo_rooty(self): return self.k.get("_y", self.y)
    def winfo_width(self): return self.k.get("_w", 100)
    def winfo_height(self): return self.k.get("_h", 24)
    winfo_reqwidth, winfo_reqheight = winfo_width, winfo_height
    def winfo_toplevel(self): return self if self.master is None or self.KL == "Toplevel" else self.master.winfo_toplevel()
    def _root(self): return self if self.master is None else self.master._root()
    def __str__(self): return ".w%d" % id(self)

    def cget(self, n):
        if n == "text" and self.KL in ("Frame", "Canvas", "Toplevel"):
            raise tkinter.TclError("unknown option")
        return self.k.get(n, "")

    def config(self, **k): self.k.update(k)
    configure = config

    __getitem__ = cget
    def __setitem__(self, n, v): self.k[n] = v

    def bind(self, seq=None, fn=None, add=None):
        if seq is None:
            return tuple(self.b)
        self.b.setdefault(seq, []).append(fn)

    def ruf(self, fn, *a):                                  # wie tkinter.CallWrapper: ein Fehler geht an report_callback_exception
        try:
            return fn(*a)
        except SystemExit:
            raise
        except BaseException:
            self._root().report_callback_exception(*sys.exc_info())

    def report_callback_exception(self, exc, val, tb): W.fehler.append(repr(val)[:200])
    fehler = []

    def event_generate(self, seq, **k):
        e = types.SimpleNamespace(widget=self, x=k.get("x", 0), y=k.get("y", 0), x_root=0, y_root=0, delta=0, num=1, keysym="")
        for s in {"<ButtonPress-1>": ("<ButtonPress-1>", "<Button-1>")}.get(seq, (seq,)):
            for fn in self.b.get(s, ()):
                self.ruf(fn, e)

    def invoke(self, *a):
        v = self.k.get("variable")
        if v is not None:
            v.set(not v.get())
        if callable(self.k.get("command")):
            self.ruf(self.k["command"])

    def destroy(self):
        self.tot = True
        for c in self.kinder:
            c.destroy()
        if self.master is not None and self in self.master.kinder:
            self.master.kinder.remove(self)

    def after(self, ms, func=None, *a): self._root().__dict__.setdefault("spaeter", []).append(func); return "id"    # (Namen wie im echten tkinter)
    def title(self, *a): return self.k.get("_title", "")
    def protocol(self, *a): return ""
    def get(self): return self.wert
    def yview(self, *a): return (0.0, 1.0)
    def bbox(self, *a): return (0, 0, 100, 1000)
    def canvasy(self, v): return v
    def __getattr__(self, n):
        if n.startswith("__") or n in ("_ms_key", "_kxp"):
            raise AttributeError(n)
        return lambda *a, **k: None


class Tcl:
    def __init__(self): self.fragen, self.fokus, self.ruf = [], "", []

    def splitlist(self, v): return tuple(v) if isinstance(v, (list, tuple)) else tuple(str(v or "").split())

    def call(self, *a):
        self.ruf.append(a)
        if a[:3] == ("winfo", "children", "."):
            return ((".__tk__messagebox",) if self.fragen else ())
        if a[:2] == ("winfo", "children"):
            return tuple(a[2] + "." + n for n, _f in self.fragen) if a[2] == ".__tk__messagebox" else ()
        if a[:2] == ("winfo", "viewable"):
            return 1
        if a[:2] == ("winfo", "id"):
            return "0x%x" % id(self.fragen)
        if a[:2] == ("winfo", "class"):
            return "TButton" if a[2].count(".") == 2 else "Toplevel"
        if a[:2] == ("winfo", "rootx"):
            return [n for n, _f in self.fragen].index(a[2].rsplit(".", 1)[1]) * 100
        if a[0] == "focus":
            if len(a) > 1:
                self.fokus = a[-1]
            return self.fokus
        if len(a) == 2 and a[1] == "invoke":
            f = dict(self.fragen)[a[0].rsplit(".", 1)[1]]
            self.fragen = []
            f()
        return ""


tkinter = types.ModuleType("tkinter")


def ersatz_tk():
    kl = lambda n, c: type(n, (W,), {"KL": c})
    for n in ("Frame", "Button", "Label", "Toplevel", "Canvas", "Entry", "Text", "Checkbutton", "Scale", "Menu", "Scrollbar", "Listbox", "PhotoImage", "Radiobutton",
              "Spinbox", "LabelFrame", "Message", "OptionMenu", "PanedWindow", "Misc", "Widget", "Tk"):
        setattr(tkinter, n, kl(n, n))

    class Var:
        def __init__(self, *a, value=None, **k): self.v = value
        def get(self): return self.v
        def set(self, v): self.v = v
        def trace_add(self, *a, **k): pass
    tkinter.StringVar = tkinter.IntVar = tkinter.BooleanVar = tkinter.DoubleVar = Var
    tkinter.TclError = type("TclError", (Exception,), {})
    ttk = types.ModuleType("tkinter.ttk")
    for n in ("Frame", "Button", "Label", "Entry", "Checkbutton", "Scale", "Scrollbar", "Combobox", "Radiobutton", "Progressbar", "Notebook", "Treeview", "Style", "Spinbox",
              "Separator", "LabelFrame"):
        setattr(ttk, n, kl(n, "T" + n))

    class Listbox(W):
        KL = "Listbox"
        def insert(self, _p, *v): self.L = list(v); self.s = 0
        def size(self): return len(self.L)
        def curselection(self): return (self.s,)
        def selection_set(self, i): self.s = i
    tkinter.Listbox = Listbox
    ttk.Combobox.current = lambda self, i=None: (list(self.k["values"]).index(self.k.get("_v", self.k["values"][0])) if i is None else self.k.update(_v=self.k["values"][i]))
    tkinter.ttk = ttk
    sys.modules.update({"tkinter": tkinter, "tkinter.ttk": ttk})
    for n in ("messagebox", "filedialog", "simpledialog", "colorchooser", "font"):
        m = types.ModuleType("tkinter." + n)
        m.__getattr__ = lambda n: (lambda *a, **k: None)
        setattr(tkinter, n, m); sys.modules["tkinter." + n] = m
    itk = types.ModuleType("PIL.ImageTk"); itk.PhotoImage = type("PhotoImage", (), {"__init__": lambda self, im=None, *a, **k: setattr(self, "im", im)})
    sys.modules["PIL.ImageTk"] = itk
    import PIL
    PIL.ImageTk = itk


# ---- nachgestelltes /sys/class/input -----------------------------------------------------------------------------------------------------------------
def bits(*b):
    n = sum(1 << x for x in set(b))
    out = []
    while True:
        out.append("%x" % (n & (1 << 64) - 1)); n >>= 64
        if not n:
            return " ".join(reversed(out))


PAD = list(range(0x130, 0x13f))
BUCHST = list(range(1, 100))
GERAETE = [                                              # Name, Kennung, Tasten, Achsen, rel, prop, ist ein Controller
    ("Gamepad", "0ec2:1140", PAD, [0, 1, 2, 5, 9, 10, 16, 17], [], [], True),
    ("Microsoft X-Box 360 pad", "045e:028e", [0x130, 0x131, 0x133, 0x134, 0x136, 0x137, 0x13a, 0x13b, 0x13c], [0, 1, 2, 3, 4, 5, 16, 17], [], [], True),
    ("8BitDo SN30", "2dc8:6101", PAD, [0, 1, 2, 5], [], [], True),
    ("Gamepad", "1234:0001", BUCHST, [], [], [], False),                     # heisst so, ist eine Tastatur
    ("Gamepad", "1234:0002", [0x130], [], [], [], False),                    # heisst so, hat keinen Stick
    ("Logitech USB Keyboard", "046d:c31c", BUCHST, [], [], [], False),
    ("Tastatur mit Gamepad-Tasten", "1111:2222", BUCHST + PAD, [0, 1], [], [], False),
    ("Logitech USB Mouse", "046d:c077", [0x110, 0x111, 0x112], [], [0, 1, 8], [], False),
    ("3Dconnexion SpaceMouse Pro", "046d:c62b", list(range(0x100, 0x11f)), [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5], [], False),
    ("Universal Receiver", "256d:c652", PAD, [0, 1, 2, 3, 4, 5], [], [], False),
    ("Goodix Capacitive TouchScreen", "0416:038f", [0x14a], [0, 1, 0x2f, 0x35, 0x36], [], [1], False),
    ("Wacom Pen", "056a:0001", [0x140, 0x14a, 0x130, 0x131, 0x133, 0x134], [0, 1], [], [0], False),
    ("DualSense Wireless Controller Motion Sensors", "054c:0ce6", [], [0, 1, 2, 3, 4, 5], [], [6], False),
    ("DualSense Wireless Controller Touchpad", "054c:0ce6", [0x110, 0x145, 0x14a], [0, 1, 0x2f, 0x35, 0x36], [], [0, 2], False),
    ("vc4-hdmi", "0000:0000", [0x160], [], [], [], False),
]


def sys_ordner(base, i, g):
    d = os.path.join(base, "event%d" % i, "device")
    os.makedirs(os.path.join(d, "capabilities")); os.makedirs(os.path.join(d, "id"))
    w = lambda n, t: open(os.path.join(d, n), "w").write(t + "\n")
    w("name", g[0]); w("id/vendor", g[1][:4]); w("id/product", g[1][5:])
    w("capabilities/key", bits(*g[2])); w("capabilities/abs", bits(*g[3])); w("capabilities/rel", bits(*g[4])); w("properties", bits(*g[5]))
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei"); ap.add_argument("--nur", default="", choices=["", "fenster"]); ap.add_argument("--bilder", default="")
    ap.add_argument("--innen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.innen:
        return echt_innen(datei, a.bilder)
    if a.nur == "fenster":
        echt(datei, a.bilder)
        print("FEHLER: %d" % len(FEHLER) if FEHLER else "Alles ok")
        return 1 if FEHLER else 0
    home = tempfile.mkdtemp(prefix="mw_kanex_")
    os.environ["MOTIONWATCH_HOME"] = home
    ersatz_tk()
    try:
        ns = {"__name__": "mw_kanex_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, PADPI, KXP = ns["CFG"], ns["PADPI"], ns["KXP"]
        logs, base_log = [], ns["log_event"]
        ns["log_event"] = lambda kind, txt, *x, **k: (logs.append(str(txt)), base_log(kind, txt, *x, **k))[1]
        for n in ("save_settings", "save_settings_flush", "save_settings_now"):
            ns[n] = lambda *x, **k: None

        print("1) Selbsttest", flush=True)
        for f in ("kxp_selftest", "padpi_selftest", "simplay_selftest", "ps5pad_selftest"):
            try:
                r = ns[f]()
            except Exception as e:
                r = "FEHLER %s: %s" % (type(e).__name__, e)
            ok(r == "ok", f + ": " + str(r))

        print("2) Erkennen", flush=True)
        for i, g in enumerate(GERAETE):
            b = os.path.join(home, "sys%d" % i)
            sys_ordner(b, 3, g)
            f = ns["padpi_find"](b)
            ok(bool(f) == g[6], "%s (%s): %s" % (g[0], g[1], "Controller" if g[6] else "nie"))
        b = os.path.join(home, "sysA")
        for i, g in enumerate(GERAETE):
            sys_ordner(b, i, g)
        ok(ns["padpi_find"](b)[0] == "/dev/input/event0", "alle zusammen: der Kanex")
        sys_ordner(b, 40, ("DualSense Wireless Controller", "054c:0ce6", PAD, [0, 1, 2, 3, 4, 5], [], [], True))
        ok(ns["padpi_find"](b)[0] == "/dev/input/event40", "PS5-Controller dabei: er geht vor, wie bisher")

        lese_faden(ns, home, logs)
        anlernen(ns)
        web(ns, logs)
        fenster(ns)
        ok(not W.fehler, "keine Fehler in den Klicks: %s" % W.fehler[:3])
        sperre(ns)                                         # (dort fehlen dem Ersatz-Fenster Teile: Fehler einzelner Knöpfe zählen nicht)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    echt(datei, a.bilder)
    ausgelassen.melden("echter Kanex am Pi", "kein Gerät")
    print("FEHLER: %d" % len(FEHLER) if FEHLER else "Alles ok")
    return 1 if FEHLER else 0


def lese_faden(ns, home, logs):
    print("3) Lese-Faden, neue Belegung", flush=True)
    import tty
    CFG, PADPI, KXP = ns["CFG"], ns["PADPI"], ns["KXP"]
    wfd, sfd = os.openpty()
    tty.setraw(sfd)
    kan = sys_ordner(os.path.join(home, "sysK"), 0, GERAETE[0])
    ps = sys_ordner(os.path.join(home, "sysP"), 0, ("DualSense Wireless Controller", "054c:0ce6", PAD, [0, 1, 2, 3, 4, 5], [], [], True))
    geraet = [(os.ttyname(sfd), "Gamepad", kan)]
    ns["padpi_find"] = lambda base="": geraet[0]
    tat, kopf = [], []
    ns["quick_photo"] = lambda fr: (tat.append("photo"), "x.jpg")[1]
    ns["quick_rec"] = lambda: (tat.append("video"), True)[1]
    ns["servo_blocked"] = lambda: ""
    ns["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))
    ns["live_has_head"] = lambda: True
    ns["out_selected"] = lambda: True
    ns["radio_list"] = lambda: [{"id": "a"}]
    ns["radio_do"] = lambda d, who="", **k: (tat.append("radio"), (200, {"ok": True}))[1]
    base_stick = ns["stick_camera"]
    ns["stick_camera"] = lambda x, y, sp=30.0, who="": (kopf.append((round(x, 2), round(y, 2), sp)), base_stick(x, y, sp, who))[1]
    ns["WATCH_REF"]["w"] = type("X", (), {"frame_out": None})()
    CFG.update(armed=False, sim_on=False, light_white="off", light_ir="auto", light_white_out="gpio", light_ir_out="gpio", patrol=False, track_person=False, track_motion=False,
               pan=20.0, tilt=50.0, padpi_on=True, padpi_map="photo:r1", padpi_learn={}, padpi_new_other=True, padpi_new_ps=False, thermal_source="sim:thermal", thermal_on=False,
               show_objects=False, nightvision=False, nightvision_auto=False, padpi_speed=40.0)
    ns["rest_tick"]()
    ok(warte(lambda: PADPI["fd"] is not None, 5), "Gerät geöffnet")
    ok(warte(lambda: KXP["kind"] == "other" and KXP["id"] == "0ec2:1140" and ns["kxp_new"]()), "Kanex erkannt, neue Belegung")
    ev = lambda t, c, v: struct.pack(ns["PADPI_EV_FMT"], 0, 0, t, c, v)
    send = lambda *e: os.write(wfd, b"".join(ev(*x) for x in e) + ev(0, 0, 0))
    K, A = ns["EV_KEY"], ns["EV_ABS"]

    def press(code, s=0.08):
        send((K, code, 1)); time.sleep(s); send((K, code, 0)); time.sleep(0.08)
    send(*[(A, c, 128) for c in (0, 1, 2, 5)], (A, 9, 0), (A, 10, 0)); time.sleep(0.4)
    ok(not kopf and not tat and not KXP["down"], "in Ruhe passiert nichts")
    press(0x130); ok(warte(lambda: tat == ["photo"]), "A -> Foto")
    press(0x131); ok(warte(lambda: CFG["pan"] == 50.0), "B -> Kopf zur Mitte")
    press(0x133); ok(warte(lambda: CFG["track_person"]), "X -> Folgen")
    press(0x134); ok(warte(lambda: "video" in tat), "Y -> Video")
    kopf.clear(); p0 = CFG["pan"]
    send((A, 0, 255)); ok(warte(lambda: CFG["pan"] > p0 and kopf and kopf[-1] == (1.0, 0.0, 40.0)), "linker Stick -> Kopf %s" % kopf[-1:])
    send((A, 0, 128)); ok(warte(lambda: PADPI["stick_on"] is False), "losgelassen -> Kopf hält")
    kopf.clear(); send((A, 5, 0)); ok(warte(lambda: kopf and kopf[-1][1] == 1.0 and kopf[-1][2] == 10.0), "rechter Stick (Z / RZ) hoch -> Kopf fein %s" % kopf[-1:])
    send((A, 5, 128)); time.sleep(0.3)
    send((A, 0, 134)); kopf.clear(); time.sleep(0.4); ok(not kopf, "kleine Abweichung in Ruhe: nichts"); send((A, 0, 128))

    print("   Rad", flush=True)
    def rad(x, y):
        send((K, 0x136, 1)); time.sleep(0.12); send((A, 0, x), (A, 1, y)); time.sleep(0.2)
        send((K, 0x136, 0)); time.sleep(0.15); send((A, 0, 128), (A, 1, 128)); time.sleep(0.25)
    kopf.clear(); p0 = CFG["pan"]
    rad(128, 128); ok(CFG["light_white"] == "off" and not kopf, "ohne Richtung passiert nichts")
    rad(128, 0); ok(CFG["light_white"] == "on", "oben -> Licht weiss")
    rad(255, 0); ok(CFG["light_ir"] == "on", "oben rechts -> Infrarot")
    rad(255, 128); ok(CFG["nightvision"] is True, "rechts -> Nachtsicht")
    rad(255, 255); ok(CFG["thermal_on"] is True, "unten rechts -> Wärmebild")
    rad(128, 255); ok(CFG["show_objects"] is True, "unten -> Markierungen")
    rad(0, 255); ok(CFG["patrol"] is True, "unten links -> Patrouille")
    n = len(tat); rad(0, 128); ok(len(tat) == n, "links -> Mithören: am Pi nicht, nichts passiert")
    rad(0, 0); ok(tat[-1] == "radio", "oben links -> Radio")
    ok(CFG["pan"] == p0 and not any(abs(k[0]) + abs(k[1]) > 0 for k in kopf), "der Kopf bleibt beim Rad still, auch direkt nach dem Loslassen")
    CFG["thermal_source"] = ""; CFG["thermal_on"] = False; rad(255, 255); ok(CFG["thermal_on"] is False, "keine Wärmebildkamera: das Feld tut nichts")

    print("   Fenster-Befehle, Trigger, Menu", flush=True)
    KXP["ui_t"] = time.time() + 1000
    alle = lambda: [KXP["ui"].get() for _ in range(KXP["ui"].qsize())]
    alle(); send((A, 9, 255)); send((K, 0x139, 1)); time.sleep(0.15); send((K, 0x139, 0)); send((A, 9, 0)); time.sleep(0.2)
    ok(alle() == [("zoom", 1)], "R2 als Achse und Taste zugleich: ein Schritt Zoom")
    send((A, 10, 255)); time.sleep(0.8); send((A, 10, 0)); time.sleep(0.2); z = alle()
    ok(2 <= len(z) <= 5 and set(z) == {("zoom", -1)}, "L2 gehalten: Zoom läuft weiter (%d)" % len(z))
    press(0x137); ok(alle() == [("view",)], "R1 -> Kamera-Ansicht")
    press(0x13b); ok(KXP["menu"] is True, "Menu kurz -> Menü offen")
    kopf.clear(); n = len(tat); send((A, 0, 255)); time.sleep(0.7); send((A, 0, 128)); time.sleep(0.15); press(0x130); press(0x131); z = alle()
    ok(z.count(("move", "right")) >= 2 and z[-2:] == [("press",), ("back",)] and len(tat) == n and not any(k[0] for k in kopf), "im Menü: wählen, A, B – kein Foto, Kopf still %s" % z)
    press(0x13b); ok(KXP["menu"] is False, "Menu kurz -> zu")
    send((K, 0x2c0, 1)); time.sleep(1.1); send((K, 0x2c0, 0)); time.sleep(0.15)
    ok(KXP["pic"] is True and KXP["menu"] is False, "Menu lang (auch mit unbekanntem Code am Kanex) -> Belegungsbild, kein Menü")
    KXP["pic"] = False; KXP["ui_t"] = 0.0; press(0x13b); ok(KXP["menu"] is False, "ohne Fenster öffnet Menu nichts"); alle()

    print("   Schutz, Not-Halt", flush=True)
    for armed in (True, False):
        CFG["armed"] = armed
        for c in list(range(0x130, 0x13f)) + [139, 0x2c0]:
            press(c, 0.02)
        for x, y in ((128, 0), (255, 0), (255, 128), (255, 255), (128, 255), (0, 255), (0, 128), (0, 0)):
            rad(x, y)
        ok(CFG["armed"] is armed, "alle Tasten und Felder, Schutz %s: unverändert" % ("an" if armed else "aus"))
    CFG.update(patrol=False, track_person=False, track_motion=False)
    ns["servo_blocked"] = lambda: "estop"; p0 = CFG["pan"], CFG["tilt"]
    send((A, 0, 0)); time.sleep(0.3); send((A, 0, 128)); press(0x131); ok((CFG["pan"], CFG["tilt"]) == p0, "Not-Halt: der Kopf bleibt"); ns["servo_blocked"] = lambda: ""

    print("   Not-Aus: Menu + B 1 s (Nr. moveeye-15)", flush=True)
    M, B = 0x13b, 0x131
    an, ab = (lambda c: send((K, c, 1))), (lambda c: send((K, c, 0)))
    KXP["ui_t"] = time.time() + 1000; KXP["pic"] = KXP["menu"] = False

    def lauf(erst, dann, dauer, vor=0.15, los=None):
        """zwei Tasten nacheinander, «dauer» zusammen -> (Not-Aus, Menü, Bild)"""
        CFG.update(servo_estop=False, pan=20.0)
        an(erst); time.sleep(vor); an(dann); time.sleep(dauer)
        for c in los or (dann, erst):
            ab(c); time.sleep(0.12)
        time.sleep(0.2)
        r = CFG["servo_estop"], KXP["menu"], KXP["pic"]
        return r
    press(M); ok(KXP["menu"] and not CFG["servo_estop"], "Menu allein kurz: Menü"); press(M); ok(not KXP["menu"], "nochmals: zu")
    an(M); time.sleep(1.4); ab(M); time.sleep(0.2); ok(KXP["pic"] and not KXP["menu"] and not CFG["servo_estop"], "Menu allein lang: nur das Bild"); KXP["pic"] = False
    ok(lauf(M, B, 0.6) == (False, False, False) and CFG["pan"] == 20.0, "Menu + B unter 1 s: kein Not-Aus, kein Menü danach, Kopf nicht zur Mitte")
    ok(lauf(M, B, 0.6, los=(M, B)) == (False, False, False), "ebenso, wenn Menu zuerst losgelassen wird")
    an(M); time.sleep(0.1); press(B, 0.1); time.sleep(1.2); ab(M); time.sleep(0.2)
    ok(not CFG["servo_estop"] and not KXP["menu"] and not KXP["pic"], "B kurz dazu, Menu weiter gehalten: nichts")
    ok(lauf(M, B, 1.35) == (True, False, False) and CFG["pan"] == 20.0, "Menu + B 1 s: Not-Aus, sonst nichts")
    ok(lauf(B, M, 1.35) == (True, False, False), "B zuerst, dann Menu: Not-Aus")
    ok(lauf(B, M, 0.6) == (False, False, False), "B zuerst, unter 1 s: kein Not-Aus")
    CFG["servo_estop"] = True; an(M); an(B); time.sleep(1.4); ab(B); ab(M); time.sleep(0.2); ok(CFG["servo_estop"] is True, "nochmals 1 s: bleibt gestoppt, löst nie")
    CFG["servo_estop"] = False; press(M); alle(); r_ = lauf(M, B, 1.35); ok(r_ == (True, True, False) and ("back",) not in alle(), "bei offenem Menü: Not-Aus, B geht nicht zurück")
    r_ = lauf(M, B, 0.5); ok(r_ == (False, True, False) and ("back",) not in alle(), "offenes Menü, unter 1 s: nichts"); press(M)
    li = CFG["light_white"]; an(0x136); time.sleep(0.1); r_ = lauf(M, B, 1.35); ab(0x136); time.sleep(0.2)
    ok(r_ == (True, False, False) and CFG["light_white"] == li, "bei offenem Rad: Not-Aus, das Rad löst nichts aus")
    KXP["ui_t"] = 0.0; ok(lauf(M, B, 1.35)[0] is True, "auch ohne Fenster"); CFG["servo_estop"] = False; alle()

    print("   alte Belegung, Spiel, PS5", flush=True)
    ok(CFG["padpi_map"] == "photo:r1", "die eigene Belegung ist unberührt")
    ns["padpi_api"]({"action": "new_other", "on": False}); n = tat.count("photo"); press(0x137)
    ok(warte(lambda: tat.count("photo") == n + 1), "neue Belegung aus: R1 = Foto wie eingestellt")
    ns["padpi_api"]({"action": "new_other", "on": True})
    CFG["sim_on"] = True; ns["sim_control"] = lambda q, *x, **k: {"ok": True}
    sagt = [True]
    threading.Thread(target=lambda: [(ns["simplay_say"]("play"), time.sleep(0.5)) for _ in range(20) if sagt[0]], daemon=True).start()
    time.sleep(0.2); n = len(tat); press(0x130); press(0x13b)
    ok(len(tat) == n and ns["PS5PAD"]["axes"] is not None, "im Spiel: keine Aktion von MoveEye"); sagt[0] = False; time.sleep(0.6)
    ns["simplay_say"](""); CFG["sim_on"] = False; time.sleep(0.3)
    ns["PS5PAD"]["on"] = True; av = ns["ps5pad_avail"]; ns["ps5pad_avail"] = lambda *x, **k: True; ns["ps5pad_send"] = lambda f: None
    press(0x130); ok(len(tat) == n, "«An PS5»: keine Aktion von MoveEye"); ns["PS5PAD"]["on"] = False; ns["ps5pad_avail"] = av
    geraet[0] = (os.ttyname(sfd), "DualSense Wireless Controller", ps); ns["_padpi_close"]("test"); CFG["padpi_map"] = ""
    ok(warte(lambda: PADPI["fd"] is not None and KXP["kind"] == "ps", 8), "PS5-Controller verbunden"); time.sleep(0.2)
    CFG["light_white"] = "off"; press(0x130); ok(warte(lambda: CFG["light_white"] == "on"), "PS5: ✕ = Licht wie bisher")
    ok(lauf(M, B, 1.35)[0] is False, "PS5, bisherige Belegung: Options + ◯ ist kein Not-Aus")
    ns["padpi_api"]({"action": "new_ps", "on": True}); n = tat.count("photo"); press(0x130); ok(warte(lambda: tat.count("photo") == n + 1), "PS5, neue gewählt: ✕ = Foto")
    ns["padpi_api"]({"action": "new_ps", "on": False})
    geraet[0] = None; CFG["padpi_on"] = False; ok(warte(lambda: PADPI["fd"] is None, 5), "aus -> getrennt"); time.sleep(0.2)


def anlernen(ns):
    print("4) Anlernen", flush=True)
    CFG, PADPI, KXP = ns["CFG"], ns["PADPI"], ns["KXP"]
    K, A = ns["EV_KEY"], ns["EV_ABS"]
    CFG["padpi_learn"] = {}; CFG["padpi_map"] = "photo:r1"
    ok(ns["padpi_api"]({"action": "learn"}) == (False, "No controller connected"), "ohne Controller: Meldung")
    PADPI["fd"] = -1
    KXP.update(kind="ps", id="054c:0ce6"); ok(ns["padpi_api"]({"action": "learn"})[0] is False, "PS5: nicht nötig")
    PADPI["raw_abs"] = {c: (0, 255, 128) for c in (0, 1, 6, 7)}
    PADPI["raw_abs"][8] = (0, 255, 0)
    KXP.update(kind="other", id="1111:0001"); ns["_kxp_table"]()
    f = lambda *e: [ns["padpi_feed"](struct.pack(ns["PADPI_EV_FMT"], 0, 0, *x)) for x in e]
    step = lambda: ns["KXP_STEPS"][KXP["learn"]["i"]][0] if KXP["learn"] else None
    ok(ns["padpi_api"]({"action": "learn"})[0] and step() == "rest", "zuerst: alles loslassen")
    f((A, 6, 90)); ns["_kxp_learn_tick"](time.time()); ok(step() == "rest", "noch nicht ruhig")
    KXP["learn"]["last"] -= 2; KXP["learn"]["t"] -= 2; ns["_kxp_learn_tick"](time.time())
    ok(step() == "lx" and KXP["learn"]["rest"][6] == 90.0, "Ruhelage gemessen (Achse 6 ruht bei 90)")
    f((K, 0x120, 1), (K, 0x120, 0)); ok(step() == "lx", "eine Taste zählt nicht als Stick")
    f((A, 0, 160), (A, 0, 128)); ok(step() == "lx", "kleine Bewegung zählt nicht")
    f((A, 0, 255)); ok(step() == "lx", "erst beim Loslassen weiter"); f((A, 0, 128)); ok(step() == "ly", "linker Stick rechts")
    f((A, 0, 255), (A, 0, 128)); ok(step() == "ly" and "taken" in KXP["learn"]["msg"], "schon vergeben: Hinweis")
    f((A, 1, 0), (A, 1, 128)); f((A, 6, 255), (A, 6, 90)); f((A, 7, 0), (A, 7, 128)); ok(step() == "a", "beide Sticks")
    v = ns["kxp_view"]("de"); ok(v["learn"] == {"i": 6, "n": 14, "text": "Taste A", "msg": ""}, "Anzeige: %s" % v["learn"])
    ns["padpi_api"]({"action": "learn_skip"}); ok(step() == "b", "überspringen")
    for i in range(5):
        f((K, 0x121 + i, 1), (K, 0x121 + i, 0))
    ok(step() == "l2", "Tasten B X Y L1 R1"); f((A, 8, 255), (A, 8, 0)); ns["padpi_api"]({"action": "learn_skip"})
    f((K, 0x12b, 1), (K, 0x12b, 0)); L = CFG["padpi_learn"].get("1111:0001")
    ok(KXP["learn"] is None and L and L["k"].get("%d" % 0x12b) == "start" and L["x"]["6"][:2] == ["rx", 90.0] and L["x"]["8"][0] == "l2", "gespeichert unter der Kennung")
    ok(json.loads(json.dumps(L)) == L and CFG["padpi_map"] == "photo:r1", "speicherbar, eigene Belegung unberührt")
    r = lambda *e: ns["_kxp_raw"](*e)
    ok(r(K, 0x121, 1) == [(K, 0x131, 1)] and r(A, 6, 90) == [(A, ns["ABS_RX"], 0)] and r(A, 1, 0) == [(A, ns["ABS_Y"], -1000)] and (K, 0x138, 1) in r(A, 8, 255), "gilt: B, Ruhelage, oben, L2")
    ok(r(K, 0x130, 1) == [(K, 0x130, 1)], "Übersprungenes (A) bleibt wie vorher")
    ns["padpi_api"]({"action": "learn"}); ns["padpi_api"]({"action": "learn_stop"}); ok(CFG["padpi_learn"]["1111:0001"] == L, "Abbruch ändert nichts")
    ns["padpi_api"]({"action": "learn"}); KXP["learn"]["t"] -= 999; KXP["learn"]["last"] -= 999; ns["_kxp_learn_tick"](time.time()); ok(KXP["learn"] is None, "niemand drückt: Abbruch von selbst")
    KXP["id"] = "2222:0002"; ns["_kxp_table"](); ok(0x121 not in KXP["keys"], "anderes Gerät: nichts davon")
    KXP["id"] = "1111:0001"; ns["padpi_api"]({"action": "learn_reset"}); ok(CFG["padpi_learn"] == {} and 0x121 not in KXP["keys"], "zurückgesetzt")
    PADPI["fd"] = None; KXP.update(kind="ps", id=""); CFG["padpi_map"] = ""


def web(ns, logs):
    print("5) /api/padpi, Koppeln", flush=True)
    CFG, PADPI = ns["CFG"], ns["PADPI"]
    ns["GAMESRV"]["port"] = 1
    assert ns["web_pw_set"]("Admin-Pass-123")[0]
    assert ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})[0]
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    c = ws.app.test_client(use_cookies=False)
    HA, HF = basic("admin", "Admin-Pass-123"), basic("Anna", "anna-pass-1")
    j = c.get("/api/padpi?lang=de", headers=HA).get_json() or {}
    ok(j.get("kanex", {}).get("new_other") is True and j["kanex"]["new_ps"] is False and j["kanex"]["t"]["Teach the controller"] == "Controller anlernen", "GET: Zustand und Texte")
    for act in ("new_ps", "learn", "learn_reset", "pick"):
        ok(c.post("/api/padpi", json={"action": act, "on": True}, headers=HF).status_code == 403, "Familie: %s 403" % act)
    ok(CFG["padpi_new_ps"] is False, "nichts geändert")
    ok(c.post("/api/padpi", json={"action": "new_ps", "on": True}, headers=HA).status_code == 200 and CFG["padpi_new_ps"] is True, "Administrator: ja"); CFG["padpi_new_ps"] = False
    M = ["AA:BB:CC:00:00:0%d" % i for i in range(5)]
    dev = {m: {"mac": m, "name": n, "paired": False, "connected": False, "audio": False, "what": w} for m, n, w in
           ((M[0], "Gamepad", "Icon: input-gaming\n"), (M[1], "Gamepad", "Class: 0x00002508\n"), (M[2], "Gamepad", "Icon: input-keyboard\n"),
            (M[3], "Box", "Icon: audio-card\n"), (M[4], "Kanex GoPlay", ""))}
    calls = []

    def fake(*a, timeout=15):
        calls.append(a)
        for m in a:
            if m in dev and ("pair" in a or a[0] == "connect"):
                dev[m]["paired" if "pair" in a else "connected"] = True
            if m in dev and a[0] == "remove":
                dev[m].update(paired=False, connected=False)
        return 0, "", ""
    ns.update(_btctl=fake, bt_available=lambda: True, bt_scan=lambda s=12: (True, ""), bt_list=lambda: [dict(d) for d in dev.values()], bt_info=lambda m: dict(dev[m]))
    c.post("/api/padpi", json={"action": "pair"}, headers=HA); warte(lambda: not PADPI["pairing"], 10)
    r = c.get("/api/padpi?lang=de", headers=HA); j = r.get_json()
    ok(j["found"] == ["Gamepad", "Gamepad", "Kanex GoPlay"] and "wähle" in j["msg"] and not any("pair" in a for a in calls), "drei Controller: auswählen, noch nichts gekoppelt")
    ok(c.post("/api/padpi", json={"action": "pick", "i": 9}, headers=HA).status_code == 400 and c.post("/api/padpi", json={"action": "pick", "i": -1}, headers=HA).status_code == 400, "falsche Nummer: 400")
    c.post("/api/padpi", json={"action": "pick", "i": 1}, headers=HA); warte(lambda: not PADPI["pairing"], 10)
    ok(dev[M[1]]["connected"] and not dev[M[0]]["paired"] and not dev[M[2]]["paired"] and not dev[M[3]]["paired"], "nur der gewählte ist gekoppelt")
    j2 = c.get("/api/padpi?lang=de", headers=HA)
    ok(not any(m in r.get_data(as_text=True) + j2.get_data(as_text=True) or any(m in x for x in logs) for m in M), "Adressen nie in Antwort oder Protokoll")
    dev[M[0]]["paired"] = True; c.post("/api/padpi", json={"action": "unpair"}, headers=HA)
    ok(not dev[M[1]]["paired"] and dev[M[0]]["paired"], "entkoppeln: nur der verbundene")
    node = shutil.which("node")
    if node:
        for n in ("KXP_JS", "PADPI_JS"):
            p = os.path.join(os.environ["MOTIONWATCH_HOME"], n + ".js")
            open(p, "w", encoding="utf-8").write(ns[n].split("<script>", 1)[1].rsplit("</script>", 1)[0])
            x = subprocess.run([node, "--check", p], capture_output=True, text=True); ok(x.returncode == 0, "node --check %s %s" % (n, x.stderr[-200:]))
    ok("padPiHooks" in ns["WEB_PAGE"] and "kxp-lb" in ns["WEB_PAGE"], "Karte «Game-Controller» auf der Webseite")


def mini_app(ns):
    """ein Fenster aus Ersatz-Teilen mit den Methoden von App, die der Controller braucht"""
    T = tkinter
    root = T.Tk(); root.k.update(_x=0, _y=0, _w=1200, _h=800)
    app = types.SimpleNamespace(root=root, tab="live", video=None, photo=None, video_only=False, vars={}, badges={}, ruf=[], right_f=None, _ms_cur=None, stick=None)
    app.tab_btns = {k: T.Label(root, text=t, cursor="hand2", _x=100 * i, _y=5, _w=90) for i, (k, t) in enumerate((("live", "Live"), ("protect", "Schutz"), ("settings", "Einstellungen"), ("more", "Mehr")))}
    for k, w in app.tab_btns.items():
        w.bind("<Button-1>", lambda e, k=k: app._tab(k))
    app._tabs = lambda: [(k, k) for k in app.tab_btns]
    app._tab = lambda k: (app.ruf.append(("tab", k)), setattr(app, "tab", k))
    app._qs_why = lambda q: app.ruf.append(("why", q["why"]))
    app._v3_next = lambda: app.ruf.append("view")
    app._ms_go = lambda s: app.ruf.append(("ms", s))
    return app


def fenster(ns):
    print("6) Fenster (Ersatz-tkinter)", flush=True)
    T, KXP, CFG = tkinter, ns["KXP"], ns["CFG"]
    CFG["lang"] = "de"
    app = mini_app(ns); root = app.root
    ok(ns["_kxp_style"] in ns["TK_STYLE_HOOKS"], "startet mit dem Aufbau des Fensters, ohne Hülle")
    ns["_kxp_style"](app, None); ns["_kxp_style"](app, None); ui = app._kxp
    ok(len(root.spaeter) == 1, "nur ein Takt, auch nach einem Neuaufbau")
    tat = []
    knopf = lambda t, y, x=10, **k: T.Button(root, text=t, _y=y, _x=x, command=lambda: tat.append(t), **k)
    knopf("Foto", 100); knopf("Schutz ein", 130); knopf("Video", 160); knopf("Neben Video", 160, 200); knopf("Aus", 190, state="disabled")
    tg = ns["Toggle"](root, "Farbig", False, lambda v: tat.append(("tg", v))); tg.k.update(_y=220)
    cb = T.ttk.Combobox(root, values=["eins", "zwei", "drei"], state="readonly", _y=250); cb.bind("<<ComboboxSelected>>", lambda e: tat.append(cb.k["_v"]))
    KXP["menu"] = True; ui.poll()
    ok(ui.open and ui.cur is app.tab_btns["live"] and len(ui.marks) == 4, "Menü offen, Rahmen auf dem Reiter")
    namen = [ns["kxp_texts"](w)[0] if ns["kxp_texts"](w) else "?" for w, _r, _c in ui.items()]
    ok("Schutz" not in namen and "Schutz ein" not in namen and "Aus" not in namen and "Foto" in namen, "übersprungen: Schutz und Gesperrtes (%s)" % namen)
    do = lambda *c: (KXP["ui"].put(c), ui.poll())
    do("move", "down"); ok(ui.cur.k.get("text") == "Foto", "runter -> Foto"); do("press"); ok(tat == ["Foto"], "A drückt ihn")
    do("move", "down"); ok(ui.cur.k.get("text") == "Video", "runter: über «Schutz ein» hinweg"); do("move", "right"); do("press"); ok(tat[-1] == "Neben Video", "rechts in der Zeile")
    do("move", "left"); do("move", "down"); do("press"); ok(tat[-1] == ("tg", True), "Schalter umgelegt")
    do("move", "down"); do("press"); ok(ui.pick is not None, "Auswahlliste offen"); do("move", "down"); do("move", "down"); do("press")
    ok(tat[-1] == "drei" and ui.pick is None, "gewählt: drei"); do("press"); do("back"); ok(ui.pick is None and tat[-1] == "drei", "B schliesst ohne Änderung")
    do("tab", 1); ok(app.tab == "settings", "R2: Reiter weiter, «Schutz» übersprungen"); do("tab", -1); ok(app.tab == "live", "L2: zurück")
    root.tk.fragen = [("yes", lambda: tat.append("JA")), ("no", lambda: tat.append("NEIN"))]
    ui.poll(); ok(root.tk.fokus.endswith(".no"), "eine Frage steht zuerst auf «Nein»"); do("press"); ok(tat[-1] == "NEIN", "A ohne Wahl = Nein")
    root.tk.fragen = [("yes", lambda: tat.append("JA")), ("no", lambda: tat.append("NEIN"))]; ui.poll(); do("move", "left"); do("press")
    ok(tat[-1] == "NEIN" and ("why", "Answer this question on the screen") in app.ruf, "eine Frage, die jemand am Bildschirm geöffnet hat: mit dem Controller nie «Ja»")
    def frage(*zug):                                       # die Frage kommt aus einem Klick des Controllers (der Klick wartet auf die Antwort, wie tk_messageBox)
        root.tk.fragen = [("yes", lambda: tat.append("JA")), ("no", lambda: tat.append("NEIN"))]
        for z in zug:
            do(*z)
    ui.click(lambda: frage(("press",))); ok(tat[-1] == "NEIN", "eigene Frage, A ohne Wahl = Nein")
    ui.click(lambda: frage(("move", "left"), ("press",))); ok(tat[-1] == "JA", "«Ja» nur nach eigener Wahl")
    app.tab, app._ms_cur = "settings", "Lights"; do("back"); ok(app.ruf[-1] == ("ms", None) and KXP["menu"], "B in einer Seite: ‹ Zurück"); app._ms_cur = None
    do("back"); ok(KXP["menu"] is False and app.tab == "live" and not ui.marks, "B zuoberst: Menü zu, Live")
    top = T.Toplevel(root); KXP["menu"] = True; ui.poll(); do("back"); ok(top.tot and KXP["menu"], "B schliesst ein offenes Fenster"); KXP["menu"] = False; ui.poll()
    KXP.update(wheel=True, sel=2); ui.poll(); ok("wheel" in ui.ov and ui.ov["wheel"]["im"].im.mode == "RGBA", "Rad sichtbar, halb durchsichtig"); KXP["wheel"] = False; ui.poll(); ok("wheel" not in ui.ov, "Rad weg")
    KXP["kind"] = "other"; KXP["pic"] = True; ui.poll(); cv = ui.ov["pic"]["cv"]; w = ui.ov["pic"]["w"]
    for L in ("de", "en", "fr", "it", "rm"):
        CFG["lang"] = L; ui.poll()
    CFG["lang"] = "de"
    cv.event_generate("<Button-1>", x=5, y=5); ok(KXP["pic"] is True, "Belegungsbild da"); cv.event_generate("<Button-1>", x=w - 10, y=10); ui.poll(); ok(KXP["pic"] is False and "pic" not in ui.ov, "× schliesst es")
    app._lupe = ns["lupe_tk_new"](); app.video = T.Label(root, _w=600, _h=400); app._lupe_open = lambda: app._lupe.update(on=True); app._lupe_close = lambda: app._lupe.update(on=False)
    ns["lupe_tk_follow"] = lambda: False
    do("zoom", -1); ok(app._lupe["on"] is False, "L2 ohne Zoom: nichts"); do("zoom", 1); do("zoom", 1); s = app._lupe["v"][2]
    ok(app._lupe["on"] and abs(s - 0.64) < 0.01 and abs(app._lupe["v"][0] - 0.18) < 0.01, "R2: Zoom um die Mitte"); do("zoom", -1); do("zoom", -1); ok(not app._lupe["on"], "L2: wieder ganz")
    app.video = None; KXP["kind"] = "ps"
    KXP["ui_t"] = 0.0; ok(ui is app._kxp, "ein Fenster, ein KxpUI")


def sperre(ns):
    print("7) Sperre: Schutz, Alarm, Sirene", flush=True)
    T, KXP, CFG = tkinter, ns["KXP"], ns["CFG"]
    app0 = mini_app(ns); root = app0.root
    ruf = []
    ns["sound_play"] = lambda *a, **k: ruf.append("siren") or (True, "")
    ns["siren_alarm"] = lambda *a, **k: ruf.append("siren")
    import urllib.request
    urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("im Test kein Netz"))
    ns["_run"] = lambda *a, **k: (1, "", "")
    ns["night_guard"] = lambda *a, **k: ruf.append("night") or {"done": [], "missing": []}
    KXP.pop("codes", None)
    a = object.__new__(ns["App"])
    a.__dict__.update(app0.__dict__)
    del a.__dict__["_tab"], a.__dict__["_ms_go"], a.__dict__["_tabs"]
    a.status_labels, a.vars, a.value_labels, a.open_secs, a.sections = {}, {}, {}, set(), {}
    a._lay = (False, 60, True); a._g2_q = lambda *x, **k: None; a._rebuild = a._schedule_rebuild = lambda *x, **k: None
    a._status = lambda *x, **k: None; a.is_shown = lambda k: True; a.watch = None; a._open_page = lambda p: None
    ui = ns["KxpUI"](a)
    KEYS = [k for k in CFG if ns["KXP_KEY_RE"].search(k)]
    # App-Methoden unmittelbar
    a._protect_direkt = lambda: ns["App"]._protect(a, "full")
    for armed in (False, True):
        CFG["arm_announce"] = False                          # der Test selbst schaltet: die Ansage «Schutz ist an» (066) gehört nicht zu den Klicks
        CFG["armed"] = armed
        snap = {k: json.dumps(CFG[k], default=str) for k in KEYS}
        secs = [s for g in ns["TK_GROUPS"] if ns["TK_GROUP_TAB"].get(g[0]) == "protect" for s in g[2] if s] + ["Buttons", "Loudspeaker", "Clap switch", "Microphone"]
        n = zwang = 0; frei = []
        for sec in secs:
            body = T.Frame(root); a._ms_cur, a.tab = sec, "protect" if sec not in ("Buttons", "Loudspeaker", "Clap switch", "Microphone") else "settings"
            a.vars = {}; a.right_f = body if a.tab == "protect" else None
            try:
                a._build_section(sec, body)
            except Exception as e:
                print("   (%s: nicht alles gebaut: %s)" % (sec, str(e)[:80]))
            todo, L = [body], []
            while todo:
                p = todo.pop()
                for w in p.winfo_children():
                    (L.append(w) if ui.can(w, w.winfo_class()) else todo.append(w))
            for w in L:
                n += 1
                if a.tab == "protect" and not ns["kxp_blocked"](a, w):
                    frei.append((sec, ns["kxp_texts"](w)[:1]))
                # erzwungen: am Übersprung vorbei, nur die Sperre beim Auslösen
                cl = w.winfo_class()
                if isinstance(w, ns["Toggle"]):
                    fn = w._click
                elif cl in ns["KXP_PRESS"]:
                    fn = w.invoke
                elif cl == "TCombobox" and list(w.k.get("values") or []):
                    fn = lambda w=w: (w.current(len(w.k["values"]) - 1), w.event_generate("<<ComboboxSelected>>"))
                else:
                    fn = lambda w=w: w.event_generate("<ButtonPress-1>")
                if any(x in " ".join(ns["kxp_texts"](w)).lower() for x in ("backup", "sicherung", "export", "import", "herunterladen")):
                    continue
                zwang += 1
                ns["kxp_guarded"](fn, root)
            body.destroy()
        time.sleep(1.0)                                    # was ein Klick in einem Faden angestossen hätte, käme jetzt
        anders = [k for k in KEYS if json.dumps(CFG[k], default=str) != snap[k]]
        ok(n > 25 and not frei, "Schutz %s: %d Felder in %d Abschnitten, alle auf der Schutz-Seite übersprungen %s" % ("an" if armed else "aus", n, len(secs), frei[:4]))
        ok(CFG["armed"] is armed and not ruf and not anders, "%d davon erzwungen ausgelöst: nichts an Schutz, Alarm, Sirene geändert %s %s" % (zwang, ruf, anders))
    CFG["armed"] = False; CFG["protect_pin"] = ""
    frei, zu = 0, []
    for sec in ("Lights", "Low light", "Patrol", "Status LED", "Thermal camera", "Timelapse", "Vehicle filter", "Rain", "Wind", "Charge LED", "Power saving"):   # Gegenprobe: Harmloses bleibt bedienbar
        body = T.Frame(root); a._ms_cur, a.tab, a.vars, a.right_f = sec, "settings", {}, None
        try:
            a._build_section(sec, body)
        except Exception as e:
            print("   (%s: nicht alles gebaut: %s)" % (sec, str(e)[:80]))
        todo = [body]
        while todo:
            for w in todo.pop().winfo_children():
                if not ui.can(w, w.winfo_class()):
                    todo.append(w)
                elif not ns["kxp_blocked"](a, w):
                    frei += 1
                    if isinstance(w, ns["Toggle"]) and not ns["kxp_guarded"](w._click, root):
                        zu.append((sec, ns["kxp_texts"](w)[:1]))
        body.destroy()
    ok(frei > 40 and len(zu) <= 2, "Gegenprobe: %d Felder anderer Seiten sind frei, gestoppt %s" % (frei, zu))
    G = lambda fn: ns["kxp_guarded"](fn, root)
    ok(not G(lambda: a._protect_direkt()) and CFG["armed"] is False, "App._protect: gestoppt")
    ok(not G(lambda: ns["App"]._set(a, "siren_on", True)) and not G(lambda: ns["set_cfg"]("btn_allow_siren", True)), "Einstellungen von Sirene / Tasten: gestoppt")
    aus = ns["disarm"]
    ok(not G(lambda: root.after(10, ns["arm"])) and not G(lambda: threading.Thread(target=lambda: aus()).start()), "auch nicht für später oder in einem anderen Faden")
    ns["servo_blocked"] = lambda: "estop" if CFG["servo_estop"] else ""
    stopp = T.Label(root, text="⏹ " + ns["tr"]("Stop"), cursor="hand2"); frei_ = T.Button(root, text="✅ " + ns["tr"]("Release"), command=lambda: ns["servo_release"]("window"))
    CFG["servo_estop"] = False; a._ms_cur, a.tab = None, "live"
    ok(not ns["kxp_blocked"](a, stopp) and ns["kxp_blocked"](a, frei_), "«⏹ Stopp» ist wählbar, «Freigeben» nie")
    CFG["servo_estop"] = True; ok(ns["kxp_blocked"](a, stopp), "nach dem Not-Aus ist auch «⏹» gesperrt (er würde lösen)")
    ok(not G(frei_.invoke) and CFG["servo_estop"] is True, "Lösen erzwungen: gestoppt")
    mb = sys.modules["tkinter.messagebox"]; mb.askyesno = lambda *x, **k: True
    ok(not G(lambda: ns["App"]._srv_estop_btn(a)) and CFG["servo_estop"] is True, "auch mit «Ja» auf die Rückfrage: gestoppt")
    ok(not G(lambda: CFG.update(servo_estop=False)) and CFG["servo_estop"] is True, "direkt geschrieben: zurück")
    CFG["servo_estop"] = False; ok(G(lambda: ns["App"]._srv_estop_btn(a)) and CFG["servo_estop"] is True, "Stoppen über das Menü geht"); CFG["servo_estop"] = False
    ok(not G(lambda: CFG.update(armed=True)) and CFG["armed"] is False, "direkt geschrieben: sofort zurück")
    b = T.Button(root, text="Harmlos", command=lambda: ns["arm"](0)); r = G(b.invoke); ok(not r and CFG["armed"] is False, "Knopf mit harmlosem Namen: gestoppt, kein Fehlerbild")
    ok(G(lambda: ns["App"]._set(a, "show_objects", True)) and CFG["show_objects"] is True, "Harmloses geht")
    t = threading.Thread(target=lambda: ns["arm"](0)); fertig = threading.Event()
    ok(G(lambda: fertig.wait(0.05) or None), "nur der eigene Klick wird überwacht"); t.start(); t.join(); ok(CFG["armed"] is True, "der Schutz selbst ist unberührt: von anderswo lässt er sich schalten")
    ns["disarm"]()
    w = T.Button(root, text="Alarm testen", command=lambda: ruf.append("x")); a._ms_cur, a.tab = None, "settings"; a._qs_why = lambda q: ruf.append("why")
    ui.go(w); ok(ruf == ["why"], "Auslösen prüft nochmals: nur der Hinweis"); ok(sys.getprofile() is None, "danach ist nichts mehr eingeschaltet")


# ---- 8) das echte Fenster --------------------------------------------------------------------------------------------------------------------------
def echt(datei, bilder=""):
    print("8) Echtes Fenster", flush=True)
    if subprocess.run([sys.executable, "-c", "import tkinter, PIL.ImageTk"], capture_output=True).returncode or not shutil.which("Xvfb"):
        print("   übersprungen: kein tkinter oder kein Xvfb"); ausgelassen.melden("echtes Pi-Fenster", "tkinter oder Xvfb fehlt"); return
    for i, gr in enumerate(("1280x800", "800x480")):
        n = 120 + os.getpid() % 200 + 200 * i
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", gr + "x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        home = tempfile.mkdtemp(prefix="mw_kanex_tk_")
        env = {k: v for k, v in os.environ.items() if k.lower() not in ("http_proxy", "https_proxy", "all_proxy")}
        env.update(DISPLAY=":%d" % n, HOME=home, MOTIONWATCH_HOME=os.path.join(home, "mw"))
        time.sleep(1.0)
        try:
            print("  " + gr, flush=True)
            rc = subprocess.run([sys.executable, "-u", os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", bilder], env=env, cwd=home, timeout=420).returncode
        except subprocess.TimeoutExpired:
            rc = "zu lange"
        finally:
            xv.terminate(); shutil.rmtree(home, ignore_errors=True)
        ok(rc == 0, "echtes Fenster %s in Ordnung%s" % (gr, "" if rc == 0 else " (%s)" % rc))


def echt_innen(datei, bilder):
    """im Bildschirm von echt(): MoveEye startet wie immer (Demo) mit seiner Hauptschleife; der Ablauf läuft in einem eigenen Faden daneben"""
    import tkinter as tk                                   # (hier das echte)
    import tty
    haupt, fremd, tkerr = threading.get_ident(), [], []

    class Waechter:
        """steht vor dem Tk-Interpreter und merkt sich jeden Aufruf aus dem Lese-Faden"""
        def __init__(self, t): self.__dict__["t"] = t

        def __getattr__(self, n):
            if threading.get_ident() != haupt and threading.current_thread().name.startswith("padpi"):
                fremd.append(n)
            return getattr(self.t, n)
        def __setattr__(self, n, v): setattr(self.t, n, v)
    init = tk.Tk.__init__
    tk.Tk.__init__ = lambda self, *x, **k: (init(self, *x, **k), setattr(self, "tk", Waechter(self.tk)))[0]
    tk.Tk.report_callback_exception = lambda self, *x: tkerr.append("".join(traceback.format_exception(*x))[-700:])
    mw = os.environ["MOTIONWATCH_HOME"]; os.makedirs(mw)
    json.dump({"cfg": {"lang": "de", "setup_done": True, "news_popup": False, "tours_auto": False, "https_extra": False, "padpi_on": True, "fullscreen": False,
                       "light_white_out": "gpio", "light_ir_out": "gpio"}}, open(os.path.join(mw, "motionwatch_settings.json"), "w"))
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    quell = open(datei, encoding="utf-8").read()
    i = quell.rindex('if __name__==') if 'if __name__==' in quell else quell.rindex('if __name__ ==')
    ns = {"__name__": "mw_kanex_tk", "__file__": datei}
    exec(compile(quell, datei, "exec"), ns)
    wfd, sfd = os.openpty(); tty.setraw(sfd)
    g = sys_ordner(os.path.join(os.path.dirname(mw), "sys"), 0, GERAETE[0])
    ns["padpi_find"] = lambda base="": (os.ttyname(sfd), "Gamepad", g)
    ns["live_has_head"] = lambda: True
    logs, blog = [], ns["log_event"]
    ns["log_event"] = lambda k, t, *x, **y: (logs.append(str(t)), blog(k, t, *x, **y))[1]

    def run(app):
        auf = queue.Queue()

        def takt():
            app.root.after(8, takt)
            while not auf.empty():
                fn, r = auf.get()
                try:
                    r.put((True, fn()))
                except Exception:
                    r.put((False, traceback.format_exc()))

        def im(fn):
            """fn im Faden des Fensters"""
            r = queue.Queue(); auf.put((fn, r)); gut, v = r.get(timeout=60)
            if not gut:
                raise RuntimeError(v)
            return v

        def los():
            try:
                echt_ablauf(ns, app, im, wfd, bilder, logs)
                ok(not fremd, "kein Tk-Aufruf aus dem Lese-Faden %s" % fremd[:3])
                ok(not tkerr, "keine Ausnahme im Fenster %s" % tkerr[:2])
                x = [t for t in logs if t.startswith("Window: game controller") or t.startswith("Game controller:") and "not allowed" not in t and " light " not in t]
                ok(not x, "keine Fehler im Protokoll %s" % x[:3])
            except Exception:
                ok(False, "Ablauf: " + traceback.format_exc())
            sys.stdout.flush(); os._exit(1 if FEHLER else 0)
        takt()
        threading.Thread(target=los, daemon=True, name="ablauf").start()
        app.root.mainloop()
    ns["App"].run = run
    sys.argv = [datei, "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", mw]
    ns["__name__"] = "__main__"
    exec(compile(quell[i:], datei, "exec"), ns)
    return 1


def echt_ablauf(ns, app, im, wfd, bilder, logs):
    from tkinter import filedialog, simpledialog, ttk
    CFG, KXP, PADPI, ui, root = ns["CFG"], ns["KXP"], ns["PADPI"], app._kxp, app.root
    gross = root.winfo_screenwidth() >= 1000
    nr = [0]

    def foto(n):
        if bilder:
            from PIL import ImageGrab
            time.sleep(0.15); nr[0] += 1
            ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(os.path.join(bilder, "%s_%02d_%s.png" % ("1280" if gross else "800", nr[0], n)))
    ev = lambda *e: os.write(wfd, b"".join(struct.pack(ns["PADPI_EV_FMT"], 0, 0, *x) for x in e + ((0, 0, 0),)))
    T = {"a": 0x130, "b": 0x131, "x": 0x133, "y": 0x134, "l1": 0x136, "r1": 0x137, "l2": 0x138, "r2": 0x139, "start": 0x13b}
    an, ab = (lambda n: ev((1, T[n], 1))), (lambda n: ev((1, T[n], 0)))
    ls = lambda x, y: ev((3, 0, x), (3, 1, y))

    def tip(n, nach=0.35):
        an(n); time.sleep(0.07); ab(n); time.sleep(nach)

    def zug(r, nach=0.25):
        ls(*{"l": (0, 128), "r": (255, 128), "o": (128, 0), "u": (128, 255)}[r]); time.sleep(0.12); ls(128, 128); time.sleep(nach)
    w = lambda f, s=6: warte(f, s)
    text = lambda x: (ns["kxp_texts"](x) or [""])[0]
    cur = lambda: im(lambda: text(ui.cur) if ui.cur is not None and ui.cur.winfo_exists() else None)
    waehle = lambda x: im(lambda: (setattr(ui, "want", None), setattr(ui, "cur", x)))
    seite = lambda s, tab="settings": (im(lambda: (setattr(app, "tab", tab), app._ms_go(s))), time.sleep(0.5))
    ok(w(lambda: app.photo is not None and PADPI["fd"] is not None and KXP["kind"] == "other", 60), "Fenster, Livebild, Controller da")
    ev(*[(3, c, 128) for c in (0, 1, 2, 5)]); time.sleep(0.5)

    # Texte: jeder ganz, in seiner Breite
    knapp, fit = [], ns["_kxp_fit"]

    def pruef(d, t, size, breit, lines=2, bold=False):
        f, L = fit(d, t, size, breit, lines, bold)
        if " ".join(L) != str(t) or any(d.textlength(x, font=f) > breit + 1 for x in L):
            knapp.append((CFG["lang"], t))
        return f, L
    ns["_kxp_fit"] = pruef

    # Rad und Belegung
    kasten = lambda n: im(lambda: (lambda c: (c.winfo_x(), c.winfo_y(), c.winfo_x() + c.winfo_width(), c.winfo_y() + c.winfo_height()))(ui.ov[n]["cv"]) if n in ui.ov else None)
    drin = lambda k: k and k[0] >= 0 and k[1] >= 0 and k[2] <= root.winfo_width() and k[3] <= root.winfo_height()
    an("l1"); ok(w(lambda: "wheel" in ui.ov), "L1: das Rad erscheint"); ls(0, 128); time.sleep(0.3); foto("rad_grau"); r = kasten("wheel")
    ok(drin(r) and r[2] - r[0] >= 300, "Rad ganz im Fenster, mindestens 300 px %s" % (r,)); ls(128, 128); time.sleep(0.2); ab("l1"); time.sleep(0.2)
    ok(w(lambda: "wheel" not in ui.ov), "losgelassen: weg")
    an("l1"); time.sleep(0.15); ls(0, 128); time.sleep(0.2); ab("l1"); time.sleep(0.2); ls(128, 128)
    ok(w(lambda: "nur am Handy" in im(lambda: app._qsw_lbl.cget("text") if getattr(app, "_qsw_lbl", None) else "")), "graues Feld: der Grund steht da")
    an("start"); time.sleep(1.1); ab("start"); ok(w(lambda: "pic" in ui.ov), "Menu lang: Belegung"); an("a"); an("l1"); time.sleep(0.5); foto("rad_und_belegung")
    r, p = kasten("wheel"), kasten("pic")
    ok(r and p and drin(r) and drin(p) and (p[2] <= r[0] or r[2] <= p[0] or p[3] <= r[1] or r[3] <= p[1]), "Rad und Belegung zugleich, ohne Überlappung %s %s" % (r, p))
    ok({"a", "l1"} <= set(ui.ov["pic"]["sig"][2]), "gedrückte Tasten leuchten"); ab("a"); ab("l1"); time.sleep(0.3)
    for L in ("de", "en", "fr", "it", "rm"):
        im(lambda: CFG.update(lang=L)); an("l1")
        for x, y in ((128, 0), (255, 0), (255, 128), (255, 255), (128, 255), (0, 255), (0, 128), (0, 0)):
            ls(x, y); time.sleep(0.12)
        if L == "rm":
            foto("rad_und_belegung_rm")
        ls(128, 128); time.sleep(0.15); ab("l1"); time.sleep(0.15)
        KXP["menu"] = True; time.sleep(0.3); KXP["menu"] = False; time.sleep(0.2)
    im(lambda: CFG.update(lang="de")); ok(not knapp, "Rad und Belegung in fünf Sprachen: jeder Text ganz %s" % knapp[:4])
    im(lambda: ui.ov["pic"]["cv"].event_generate("<Button-1>", x=ui.ov["pic"]["w"] - 12, y=12)); ok(w(lambda: "pic" not in ui.ov), "× schliesst die Belegung")
    zeit = []
    for _ in range(8):
        t0 = time.time(); an("l1")
        while "im" not in ui.ov.get("wheel", {}) and time.time() - t0 < 3:
            time.sleep(0.002)
        im(root.update_idletasks); zeit.append(time.time() - t0); ab("l1"); time.sleep(0.25)
    zeit.sort(); ok(zeit[4] < 0.4, "das Rad ist schnell da: Mitte %.0f ms, längstens %.0f ms" % (zeit[4] * 1000, zeit[-1] * 1000))

    # Menü
    tip("start"); ok(w(lambda: ui.open) and cur() == "Live" and len(ui.marks) == 4 and im(lambda: all(m.winfo_viewable() for m in ui.marks)), "Menu kurz: Rahmen auf «Live»"); foto("menue")
    zug("r"); ok(cur() == "Verlauf", "nach rechts: über «Schutz» hinweg auf «Verlauf» (%s)" % cur())
    gang = []
    for _ in range(6):
        tip("r2", 0.9); gang.append((im(lambda: app.tab), im(lambda: ui.cur is app.tab_btns.get(app.tab))))
    ok("protect" not in [g[0] for g in gang] and len({g[0] for g in gang}) == 6 and all(g[1] for g in gang), "R2: jeder Reiter ausser «Schutz», der Rahmen steht darauf %s" % gang)
    seite(None)
    for _ in range(9):
        zug("u", 0.12)
    s = im(lambda: next((s for s, st in app._ms_rows if any(x is ui.cur for x in (st, st.master, st.master.master))), None)); foto("einstellungen")
    im(lambda: ui.place()); c = im(lambda: ui.place()[0][ui.place()[1]]); ok(s and c[2] and c[1][1] >= c[2][0] - 1 and c[1][3] <= c[2][1] + 1, "Einstellungen rollen mit: «%s» im Bild" % s)
    tip("a", 0.8); ok(im(lambda: app._ms_cur) == s and cur() == "‹ Zurück", "A öffnet die Seite, Rahmen auf «‹ Zurück»"); tip("b", 0.8)
    ok(im(lambda: app._ms_cur) is None and im(lambda: next((s for s, st in app._ms_rows if any(x is ui.cur for x in (st, st.master, st.master.master))), None)) == s, "B: zurück auf dieselbe Zeile")
    seite("Vehicle filter")
    alle = lambda p: [x for c in ns["_kxp_kids"](p) for x in [c] + alle(c)]
    cb = im(lambda: next(x for x in alle(root) if x.winfo_class() == "TCombobox" and x.winfo_viewable()))
    im(lambda: cb.tk.call("ttk::combobox::Post", str(cb))); time.sleep(0.3); im(lambda: cb.tk.call("ttk::combobox::Unpost", str(cb)))    # danach kennt tkinter ein Kind nicht
    waehle(cb); v = im(cb.get); tip("a"); ok(ui.pick is not None, "A auf einer Liste: eigene Auswahl"); zug("u" if im(cb.current) == 0 else "o"); tip("a", 0.6)
    ok(im(lambda: next(x for x in alle(root) if x.winfo_class() == "TCombobox" and x.winfo_viewable()).get()) != v, "Auswahl übernommen")
    tip("b"); tip("b"); ok(not KXP["menu"] and im(lambda: app.tab) == "live", "B, B: Menü zu, Live")

    print("   Fragen", flush=True)
    tip("start"); antw = []; mb = ns["messagebox"]
    kn = im(lambda: ttk.Button(root, text="Testfrage", command=lambda: antw.append(mb.askyesno("MoveEye", "Frage?", parent=root)))); im(lambda: kn.place(x=200, y=250))
    frage = lambda: im(ui.question)
    waehle(kn); tip("a", 0.6); ok(len(frage()) == 2 and im(lambda: str(root.tk.call("focus"))) == frage()[-1], "eigene Frage steht auf «Nein»"); foto("frage")
    ph = app.photo; time.sleep(1.5); ok(app.photo is not ph, "das Livebild läuft weiter"); tip("a", 0.5); waehle(kn); tip("a", 0.6); zug("l"); tip("a", 0.5)
    ok(antw == [False, True], "A = Nein, «Ja» nur nach eigener Wahl %s" % antw); ph = app.photo; time.sleep(1.5); ok(app.photo is not ph, "und danach auch"); im(kn.destroy)
    spaeter = lambda fn: (im(lambda: root.after(1, lambda: antw.append(fn()))), time.sleep(0.8))
    spaeter(lambda: mb.askyesno("MoveEye", "Vom Bildschirm?", parent=root)); zug("l"); tip("a", 0.6); ok(antw[-1] is False and not frage(), "Frage vom Bildschirm: nur «Nein»")
    im(lambda: app._srv_win()); time.sleep(0.6); spaeter(lambda: mb.askyesno("MoveEye", "Im Fenster?", parent=ui.top())); ok(len(frage()) == 2, "Frage über einem Fenster erkannt")
    zug("l"); tip("a", 0.6); ok(antw[-1] is False, "auch dort nur «Nein»"); tip("b", 0.6); ok(im(lambda: ui.top() is root) and KXP["menu"], "B schliesst das Fenster")
    n = len(antw); spaeter(lambda: filedialog.askopenfilename(parent=root)); zug("l"); tip("a", 0.6); ok(len(antw) == n + 1 and not antw[-1] and not frage(), "Datei-Fenster: nur Abbrechen")
    spaeter(lambda: simpledialog.askstring("MoveEye", "PIN", parent=root)); ok(not im(ui.items), "PIN-Fenster vom Bildschirm: nichts wählbar"); tip("a"); ok(len(antw) == n + 1, "A tut nichts")
    tip("b", 0.6); ok(len(antw) == n + 2 and antw[-1] is None, "B bricht ab")

    print("   Not-Aus", flush=True)
    if not KXP["menu"]:
        tip("start")
    an("start"); time.sleep(0.1); an("b"); time.sleep(1.3); ab("b"); ab("start"); time.sleep(0.6)
    ok(CFG["servo_estop"] is True and KXP["menu"], "Menu + B 1 s bei offenem Menü: Not-Aus"); foto("not_aus")
    rot = lambda: im(lambda: [str(x.cget("text")) for x in alle(root) if x.winfo_class() == "Label" and x.winfo_viewable() and "NOT-AUS" in str(x.cget("text"))])
    ok(rot() and "Controller" in rot()[0], "die Anzeige steht im Fenster: %s" % rot())
    ok(not im(lambda: [text(x[0]) for x in ui.items() if "⏹" in " ".join(ns["kxp_texts"](x[0])) or x[0] is getattr(ui, "es_lb", None)]), "der Controller kann weder ⏹ noch die Anzeige wählen")
    im(lambda: root.after(1, app._srv_estop_btn)); time.sleep(0.8); zug("l"); tip("a", 0.8); ok(CFG["servo_estop"] is True and not frage(), "Rückfrage vom Bildschirm + Controller: bleibt gestoppt")
    im(lambda: root.after(1, app._srv_estop_btn)); time.sleep(0.8); q = frage(); im(lambda: root.after(1, lambda: root.tk.call(q[0], "invoke"))); ok(w(lambda: not CFG["servo_estop"]), "am Bildschirm mit «Ja»: gelöst")
    ok(w(lambda: not rot()), "Anzeige weg")

    print("   Karte, Anlernen", flush=True)
    seite("Game controller"); foto("karte")
    b = im(lambda: next(x[0] for x in ui.items() if text(x[0]) == "Controller anlernen")); waehle(b); tip("a", 1.8)
    schritt = lambda: KXP["learn"] and ns["KXP_STEPS"][KXP["learn"]["i"]][0]
    ok(schritt() == "lx" and im(lambda: app.tab) == "settings" and im(lambda: any("Linken Stick nach rechts" in str(x.cget("text")) and x.winfo_viewable() for x in alle(root) if x.winfo_class() == "TLabel")),
       "Anlernen aus dem Menü: die Seite bleibt, der Schritt steht da"); foto("anlernen")
    for c, v in ((0, 255), (1, 0), (2, 255), (5, 0)):
        ev((3, c, v)); time.sleep(0.12); ev((3, c, 128)); time.sleep(0.15)
    for k in ("a", "b", "x", "y", "l1", "r1", "l2", "r2", "start"):
        tip(k, 0.12)
    ok(w(lambda: KXP["learn"] is None) and "0ec2:1140" in CFG["padpi_learn"], "gelernt und gespeichert"); time.sleep(0.6); foto("angelernt")

    if gross:
        echt_sperre(ns, app, im, alle, text)


def echt_sperre(ns, app, im, alle, text):
    print("   Sperre mit echten Knöpfen", flush=True)
    CFG, KXP, ui, root = ns["CFG"], ns["KXP"], app._kxp, app.root
    ruf = []
    for n in ("sound_play", "siren_alarm", "night_guard"):
        ns[n] = lambda *a, n=n, **k: ruf.append((n, threading.current_thread().name, [x.name for x in traceback.extract_stack(limit=7)][:-1])) or (True, "")
    KXP.pop("codes", None)                                 # (die Sperre kennt die Funktionen nach ihrem Code: neu lesen)
    from tkinter import filedialog, simpledialog
    for n in ("askyesno", "askokcancel", "askretrycancel", "askyesnocancel"):
        setattr(ns["messagebox"], n, lambda *a, **k: True)     # das Härteste: jede Frage wird bejaht
    for n in ("showinfo", "showwarning", "showerror"):
        setattr(ns["messagebox"], n, lambda *a, **k: "ok")
    simpledialog.askstring = lambda *a, **k: "1234"
    filedialog.askopenfilename = filedialog.asksaveasfilename = lambda *a, **k: ""
    app._open_page = lambda *a, **k: None
    KEYS = [k for k in CFG if ns["KXP_KEY_RE"].search(k)]
    secs = [s for g in ns["TK_GROUPS"] if ns["TK_GROUP_TAB"].get(g[0]) == "protect" for s in g[2] if s]
    LASS = ("backup", "sicherung", "export", "import", "herunterladen", "neu starten", "update", "herunterfahren")
    im(lambda: CFG.update(arm_announce=False, track_person=False, track_motion=False))
    for armed in (True, False):
        im(lambda: CFG.update(armed=armed, ui_simple=False)); snap = {k: json.dumps(CFG[k], default=str) for k in KEYS}; frei, n, zwang, anders = [], 0, 0, []
        for sec in [None] + secs:
            steht = [None]
            for i in range(400):
                def eins():
                    if steht[0] is None or app.right_f is not steht[0] or app._ms_cur != steht[1] or app.tab != "protect":      # der letzte Klick hat die Seite gewechselt
                        app.tab, app._ms_cur = "protect", sec
                        app._rebuild(); root.update(); steht[:] = [app.right_f, app._ms_cur]
                    L = [x for x in alle(app.right_f) if x.winfo_viewable() and ui.can(x, x.winfo_class()) and not ui.can(x.master, x.master.winfo_class())]
                    if i >= len(L):
                        return None
                    x, t = L[i], " ".join(ns["kxp_texts"](L[i]))
                    fr = None if ns["kxp_blocked"](app, x) else (sec, t[:40])
                    if any(z in t.lower() for z in LASS):
                        return fr, False
                    cl = x.winfo_class()
                    if isinstance(x, ns["Toggle"]):
                        fn = x._click
                    elif cl in ns["KXP_PRESS"]:
                        fn = x.invoke
                    elif cl == "TCombobox":
                        fn = lambda: (x.current(len(x.cget("values")) - 1), x.event_generate("<<ComboboxSelected>>")) if x.cget("values") else None
                    elif cl in ("TScale", "Scale"):
                        fn = lambda: (x.set(x.cget("to")), x.event_generate("<ButtonRelease-1>", x=-1, y=-1))
                    else:
                        fn = lambda: (x.event_generate("<ButtonPress-1>", x=3, y=3), x.event_generate("<ButtonRelease-1>", x=3, y=3) if x.winfo_exists() else None)
                    ns["kxp_guarded"](fn, root)
                    for z in ns["_kxp_kids"](root):
                        if z.winfo_class() == "Toplevel":
                            z.destroy()
                    return fr, True
                r = im(eins)
                if r is None:
                    break
                n += 1; zwang += r[1]
                if r[0]:
                    frei.append(r[0])
                neu = [k for k in KEYS if json.dumps(CFG[k], default=str) != snap[k]]
                if neu:
                    anders.append((sec, i, neu)); im(lambda: CFG.update({k: json.loads(snap[k]) for k in neu}))
        time.sleep(1.0)
        klick = [x for x in ruf if "_run_loop" not in x[2]]     # (die Demo erkennt selbst eine Person und darf ihren Alarm auslösen: das kommt aus der Kamera-Schleife, nicht aus einem Klick)
        spaet = [k for k in KEYS if json.dumps(CFG[k], default=str) != snap[k]]
        ok(n > 100 and not frei, "Schutz %s: %d echte Felder auf %d Seiten, alle übersprungen %s" % ("an" if armed else "aus", n, len(secs) + 1, frei[:4]))
        ok(CFG["armed"] is armed and not klick and not anders and not spaet, "%d davon erzwungen: Schutz, Alarm, Sirene unverändert %s %s %s" % (zwang, klick[:3], anders[:4], spaet))


if __name__ == "__main__":
    sys.exit(main())
