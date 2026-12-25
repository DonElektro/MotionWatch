#!/usr/bin/env python3
"""Test Servo-Typ pro Achse (MoveEye 4.89.0, Teil 639zzzzzzzzzzv): MG90S / SG90 180° (Standard, wie bisher), FeeTech FT90M 280°
(1000–2000 µs) und «eigener» (Drehbereich + Pulse).

  Ohne echte Hardware: die gebaute Datei wird geladen (Daten in einem Temp-Ordner) und geprüft:
    1. Standard wie bisher: 0 / 50 / 100 % = 500 / 1500 / 2500 µs an den PCA9685-Kanälen 0 / 1, ±90°; auch 270° über das alte Feld.
    2. FT90M 280° am Schwenken: 1000 / 1500 / 2000 µs, ±140°, Neigen bleibt SG90 (500–2500 µs); Grenzen: ab Werk 90° bleibt ±90°,
       140° = ganzer Bereich, mehr geht nie über das Ende; Simulator-Verbindung (sim_state pan_range 280, pan_goal 140).
    3. eigener: Drehbereich und Pulse; Unsinn (Bereich unter 100 µs) -> 1000–2000 µs; pigpio und gpiozero (Pulse pro Achse).
    4. Umzug alter Einstellungen: Datei ohne die neuen Schlüssel mit 270° / 360° zeigt «eigener» (gleicher Bereich, gleiche Pulse,
       Besitzer 13.12.2026 23:06), 180° bleibt Standard; unbekannter Typ -> Standard.
    5. Einstellungen: Auswahl (3 Vorlagen), Felder nur bei «eigener» (Fenster + Web), Unterabschnitt «Servo-Typ ▸» (servotype), Schieber-Grenzen, nur Administrator,
       Texte in de / fr / it / rm, Anleitung.
    6. Fenster (Tkinter, unter Xvfb; ohne tkinter übersprungen): Felder nur bei «eigener», Auswahl zuerst, Wechsel baut neu;
       4.90.1: «Grenzen & Richtung» zeigt den Drehbereich nur als Hinweis.
    7. 4.90.1: altes Feld «Schwenk-Servo: Drehbereich» auf der Webseite nur als Hinweis «→ jetzt unter Servo-Typ» (5 Sprachen),
       der Wert bleibt und wirkt weiter.

  python3 werkzeuge/servo_typ_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import ausgelassen

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []

LAUF = r'''
import json, os, sys, types
ns = {"__name__": "mw_servo_typ_test", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
C = ns["CFG"]; R = {}; HW = ns["Hardware"]
C.update(pan_limit=90, tilt_limit=60, pan=50.0, tilt=50.0, invert_pan=False, invert_tilt=False, pca_pan_ch=0, pca_tilt_ch=1)

class FakePCA:
    def __init__(self): self.out = []
    def pulse_us(self, ch, us): self.out.append((ch, round(us, 1)))

def pulses(pan, tilt):
    h = HW.__new__(HW); h.pca = FakePCA(); h.backend = "pca9685"
    h._servos(pan, tilt)
    return h.pca.out

# 1 standard
R["std_spec"] = [list(ns["servo_spec"]("pan")), list(ns["servo_spec"]("tilt"))]
C["pan_limit"] = 90
R["std_pulses"] = [pulses(0, 0), pulses(50, 50), pulses(100, 100)]
C["pan_servo_range"] = 270
R["std270"] = ns["servo_half"]("pan")
C["pan_servo_range"] = 180
# 2 FT90M on pan
C["pan_servo_type"] = "ft90m"
R["ft_spec"] = list(ns["servo_spec"]("pan")); R["ft_half"] = ns["servo_half"]("pan")
C["pan_limit"] = 140
R["ft_pulses"] = [pulses(0, 0), pulses(50, 50), pulses(100, 100)]
C["pan_limit"] = 90
R["ft_lim90"] = [round(x, 2) for x in HW.limits()[0]]
R["ft_clamp90"] = pulses(100, 50)
C["pan_limit"] = 140
R["ft_lim140"] = list(HW.limits()[0])
C["pan_limit"] = 180
R["ft_lim180"] = list(HW.limits()[0])
C["pan_limit"] = 140; C["pan"] = 100.0
st = ns["sim_state"]()["servo"]
R["ft_sim"] = {k: st.get(k) for k in ("pan_range", "pan_limit", "pan_goal")}
C["pan"] = 50.0
# 3 own values, nonsense, pigpio, gpiozero
C.update(tilt_servo_type="custom", tilt_servo_deg=200, tilt_servo_min_us=600, tilt_servo_max_us=2400)
R["own"] = [list(ns["servo_spec"]("tilt")), ns["servo_half"]("tilt")]
C.update(tilt_servo_min_us=1500, tilt_servo_max_us=1550)
R["own_bad"] = list(ns["servo_spec"]("tilt"))
C.update(tilt_servo_min_us=600, tilt_servo_max_us=2400)
class FakePi:
    def __init__(self): self.out = []
    def set_servo_pulsewidth(self, g, us): self.out.append((g, round(us, 1)))
h = HW.__new__(HW); h.pca = None; h.backend = "pigpio"; h.pi = FakePi(); h._servos(100, 100)
R["pigpio"] = h.pi.out
seen = []
class FakeServo:
    def __init__(self, pin, initial_value=None, min_pulse_width=None, max_pulse_width=None):
        seen.append((pin, round(min_pulse_width * 1e6), round(max_pulse_width * 1e6)))
    def close(self): pass
class FakeOut:
    def __init__(self, *a, **k): pass
gz = types.ModuleType("gpiozero"); gz.Servo = FakeServo; gz.OutputDevice = FakeOut; sys.modules["gpiozero"] = gz
C["servo_driver"] = "gpio"
h = HW.__new__(HW); h.backend = "simulation"; h.io = "none"; h._OutputDevice = None; h.pan = h.tilt = h.pi = h.pca = None
h.outs = {}; h.fail = {}; h._last_servo = None; h._pca_lights = {}
h._init_backend()
R["gpiozero"] = [h.backend, seen]
C["servo_driver"] = "auto"
# 4 migration of old settings
D = dict(ns["DEFAULTS"])
for k in ("pan_servo_type", "tilt_servo_type", "pan_servo_deg", "pan_servo_min_us", "pan_servo_max_us", "tilt_servo_deg",
          "tilt_servo_min_us", "tilt_servo_max_us"):
    C[k] = D[k]
old = {"cfg": {"pan_servo_range": 270, "servo_min_us": 600, "servo_max_us": 2500, "pan_limit": 135}}
ns["apply_settings"](old)
R["mig_old"] = [C["pan_servo_type"], C["tilt_servo_type"], list(ns["servo_spec"]("pan")), list(ns["servo_spec"]("tilt")), C["pan_servo_deg"]]
for k in ("pan_servo_type", "pan_servo_deg", "pan_servo_min_us", "pan_servo_max_us"):
    C[k] = D[k]
ns["apply_settings"]({"cfg": {"pan_servo_range": 360, "servo_min_us": 500, "servo_max_us": 2500}})
R["mig_360"] = [C["pan_servo_type"], list(ns["servo_spec"]("pan"))]
for k in ("pan_servo_type", "pan_servo_deg", "pan_servo_min_us", "pan_servo_max_us"):
    C[k] = D[k]
ns["apply_settings"]({"cfg": {"pan_servo_range": 180, "servo_min_us": 500, "servo_max_us": 2500}})
R["mig_180"] = [C["pan_servo_type"], list(ns["servo_spec"]("pan"))]
ns["apply_settings"]({"cfg": {"pan_servo_type": "xyz", "tilt_servo_type": "custom", "tilt_servo_min_us": 1500, "tilt_servo_max_us": 1550}})
R["mig_bad"] = [C["pan_servo_type"], C["tilt_servo_min_us"], C["tilt_servo_max_us"]]
ns["apply_settings"]({"cfg": {"pan_servo_type": "ft90m", "tilt_servo_type": "std"}})
R["mig_keep"] = [C["pan_servo_type"], C["tilt_servo_type"]]
# 5 settings
R["choices"] = [p[0] for p in ns["text_choice_pairs"]("pan_servo_type")]
hid = ns["tk_hidden_by"]
C.update(pan_servo_type="std", tilt_servo_type="custom")
R["vis_tk"] = [hid("pan_servo_deg"), hid("pan_servo_min_us"), hid("tilt_servo_deg"), hid("tilt_servo_max_us"), hid("pan_servo_type"), hid("pan_servo_range")]
C["pan_servo_type"] = "ft90m"
R["vis_tk"].append(hid("pan_servo_max_us"))
R["vis_rebuild"] = sorted(k for k in ns["TK_REBUILD_KEYS"] if "servo" in k)
R["vis_web"] = "SVT_WEB_JS" in ns and ns["SVT_WEB_JS"].split("<script>")[1][:40] in ns["WEB_PAGE"]
R["choices_de"] = [p[1] for p in ns["text_choice_pairs"]("tilt_servo_type")]
ns["mz_fill_sub"]()
R["sub"] = {k: ns["MENU_SUB"].get(k) for k in ("pan_servo_type", "tilt_servo_type", "pan_servo_deg", "tilt_servo_max_us", "pan_servo_range")}
sp = ns["web_specs"]()
R["specs"] = {k: [sp.get(k, {}).get(x) for x in ("min", "max")] for k in ("pan_servo_min_us", "pan_servo_max_us", "tilt_servo_deg")}
C["ui_simple"] = False
sec = [x for x in ns["web_schema"]("de") if x.get("id") == "Camera / Servos"]
R["schema"] = sorted((x.get("key"), x.get("sub")) for x in (sec[0]["sliders"] + sec[0]["texts"]) if x.get("sub") == "servotype") if sec else []
R["deny"] = all(k in ns["USER_SETTINGS_DENY"] and k in ns["APPKEY_DENY_KEYS"] and k in ns["LOCK_DENY_KEYS"]
                for k in ("pan_servo_type", "tilt_servo_type", "pan_servo_min_us", "tilt_servo_deg"))
tr = ns["tr"]
R["tr"] = {L: [tr("Pan servo: type", L), tr("Tilt servo: type", L), tr("FeeTech FT90M 280° (1000–2000 µs)", L),
               tr("own (turning range and pulses below)", L)] for L in ("de", "fr", "it", "rm", "en")}
# 7 4.90.1: the old field «Drehbereich» only as a hint (web page + window), the value stays and keeps working
mv = {}
for L in ("de", "fr", "it", "rm", "en"):
    x = [y for s_ in ns["web_schema"](L) for y in s_.get("sliders") or [] if y["key"] == "pan_servo_range"]
    mv[L] = [x[0].get("label"), x[0].get("moved"), x[0].get("sub")] if x else None
R["moved"] = mv
R["moved_js"] = "if (s.moved)" in ns["WEB_PAGE"]
C.update(pan_servo_type="std", pan_servo_range=180)
R["moved_keep"] = [list(ns["set_cfg"]("pan_servo_range", 270)), ns["servo_half"]("pan")]
C["pan_servo_range"] = 180
R["help"] = ['id="servotyp-help"' in ns["HELP_PAGE"], all('id="servotyp-help"' in (ns["HELP_X"].get(L) or "") for L in ("fr", "it", "rm"))]
print("ERG " + json.dumps(R, default=str, ensure_ascii=False))
sys.stdout.flush()
os._exit(0)
'''


# 6 window (Tkinter under Xvfb, only where tkinter exists - otherwise skipped with a note)
FENSTER = r'''
import os, sys, json
ns = {"__name__": "mw_servo_typ_fenster", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
import tkinter as tk
from tkinter import ttk
App = ns["App"]; C = ns["CFG"]; fn = ns["_menu_tk_keys"]; keys = set(ns["SERVO_TYP_KEYS"])
root = tk.Tk(); root.withdraw()
a = App.__new__(App); a.root = root; a.vars = {}; a.value_labels = {}; a.open_secs = set(); a._rb_pending = False
a._g2_q = lambda *x, **k: None; a._slide = lambda *x, **k: None
reb = []; a._schedule_rebuild = lambda: reb.append(1)
def kids(w, cls):
    out = []
    for c in w.winfo_children():
        if c.winfo_class() in cls: out.append(c)
        out += kids(c, cls)
    return out
def build():
    f = ttk.Frame(root); fn(a, f, "Camera / Servos", keys); root.update()
    return f, [str(c.cget("text")) for c in kids(f, ("TLabel", "Label"))]
R = {}
C.update(pan_servo_type="std", tilt_servo_type="std"); f, R["std"] = build(); f.destroy()
C.update(pan_servo_type="custom"); f, R["custom"] = build(); f.destroy()
C.update(pan_servo_type="std"); f, _l = build()
cb = kids(f, ("TCombobox",))[0]; cb.set(cb.cget("values")[2]); cb.event_generate("<<ComboboxSelected>>"); root.update()
R["select"] = [C["pan_servo_type"], len(reb)]
f.destroy(); C["lang"] = "de"
f = ttk.Frame(root); fn(a, f, "Camera / Servos", {"pan_servo_range", "pan_limit"}); root.update()          # 4.90.1: «Grenzen & Richtung»
R["limits"] = [[str(c.cget("text")) for c in kids(f, ("TLabel", "Label"))], len(kids(f, ("TScale", "Scale")))]
print("ERG " + json.dumps(R, ensure_ascii=False)); sys.stdout.flush(); os._exit(0)
'''


def fenster(datei, tmp):
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("  (Fenster übersprungen: kein tkinter)")
        ausgelassen.melden("Pi-Fenster", "tkinter fehlt")
        return None
    env = dict(os.environ, MOTIONWATCH_HOME=tmp)
    xv = None
    if not env.get("DISPLAY"):
        if not shutil.which("Xvfb"):
            print("  (Fenster übersprungen: kein DISPLAY und kein Xvfb)")
            ausgelassen.melden("Pi-Fenster", "Xvfb fehlt")
            return None
        n = 90 + os.getpid() % 50
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x768x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        import time
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        r = subprocess.run([sys.executable, "-c", FENSTER, datei], capture_output=True, text=True, timeout=600, env=env,
                           cwd=os.path.dirname(datei))
    finally:
        if xv:
            xv.kill()
    for ln in (r.stdout + r.stderr).splitlines():
        if ln.startswith("ERG "):
            return json.loads(ln[4:])
    print((r.stdout + r.stderr)[-2000:])
    return {}


def ok(bed, text):
    print(("  ok   " if bed else "  FEHLER ") + text)
    if not bed:
        FEHLER.append(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Servo-Typ-Test · " + os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_servotyp_")
    try:
        r = subprocess.run([sys.executable, "-c", LAUF, datei], capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, MOTIONWATCH_HOME=tmp), cwd=os.path.dirname(datei))
        R = None
        for ln in (r.stdout + r.stderr).splitlines():
            if ln.startswith("ERG "):
                R = json.loads(ln[4:])
        if R is None:
            print((r.stdout + r.stderr)[-3000:])
            ok(False, "Lauf ohne Ergebnis")
            return 1
        F = fenster(datei, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("1  Standard MG90S / SG90 180° (wie bisher)")
    ok(R["std_spec"] == [[180.0, 500.0, 2500.0], [180.0, 500.0, 2500.0]], "180°, 500–2500 µs auf beiden Achsen (%s)" % R["std_spec"])
    ok(R["std_pulses"] == [[[0, 500.0], [1, 833.3]], [[0, 1500.0], [1, 1500.0]], [[0, 2500.0], [1, 2166.7]]],
       "PCA9685: 0 / 50 / 100 %% = 500 / 1500 / 2500 µs (Neigen auf ±60° begrenzt) (%s)" % R["std_pulses"])
    ok(R["std270"] == 135.0, "altes Feld «Drehbereich» 270° gilt weiter (±135°)")
    print("2  FeeTech FT90M 280° am Schwenken")
    ok(R["ft_spec"] == [280.0, 1000.0, 2000.0] and R["ft_half"] == 140.0, "280°, 1000–2000 µs, ±140° (%s)" % R["ft_spec"])
    ok(R["ft_pulses"] == [[[0, 1000.0], [1, 833.3]], [[0, 1500.0], [1, 1500.0]], [[0, 2000.0], [1, 2166.7]]],
       "Kanal 0: 1000 / 1500 / 2000 µs, Kanal 1 (SG90) unverändert (%s)" % R["ft_pulses"])
    ok(R["ft_lim90"] == [17.86, 82.14] and R["ft_clamp90"][0] == [0, 1821.4] and R["ft_clamp90"][1] == [1, 1500.0],
       "ab Werk 90°: bleibt ±90° (17,9 … 82,1 %%, höchstens 1821 µs) (%s, %s)" % (R["ft_lim90"], R["ft_clamp90"]))
    ok(R["ft_lim140"] == [0.0, 100.0] and R["ft_lim180"] == [0.0, 100.0], "140° = ganzer Bereich, 180° geht nie über das Ende")
    ok(R["ft_sim"] == {"pan_range": 280.0, "pan_limit": 140.0, "pan_goal": 140.0}, "sim_state: %s" % R["ft_sim"])
    print("3  eigener, Unsinn, pigpio, gpiozero")
    ok(R["own"] == [[200.0, 600.0, 2400.0], 100.0], "eigener: 200°, 600–2400 µs (%s)" % R["own"])
    ok(R["own_bad"][1:] == [1000.0, 2000.0], "Puls-Bereich unter 100 µs -> 1000–2000 µs (%s)" % R["own_bad"])
    ok([x[1] for x in R["pigpio"]] == [2000.0, 2040.0], "pigpio: Pulse pro Achse (Neigen ±60° von 200° = 80 %%) (%s)" % R["pigpio"])
    ok(R["gpiozero"][0] == "gpiozero" and [x[1:] for x in R["gpiozero"][1]] == [[1000, 2000], [600, 2400]],
       "gpiozero: Pulse pro Achse beim Einrichten (%s)" % R["gpiozero"])
    print("4  Umzug alter Einstellungen")
    ok(R["mig_old"] == ["custom", "std", [270.0, 600.0, 2500.0], [180.0, 600.0, 2500.0], 270],
       "alte Datei (270°, 600 µs): zeigt «eigener» 270°, rechnet genau wie vorher (%s)" % R["mig_old"])
    ok(R["mig_360"] == ["custom", [360.0, 500.0, 2500.0]], "alte Datei 360°: «eigener» 360°, 500–2500 µs (%s)" % R["mig_360"])
    ok(R["mig_180"] == ["std", [180.0, 500.0, 2500.0]], "alte Datei 180°: bleibt Standard (%s)" % R["mig_180"])
    ok(R["mig_bad"] == ["std", 1000, 2000], "unbekannter Typ -> Standard, Unsinn-Pulse -> 1000–2000 µs (%s)" % R["mig_bad"])
    ok(R["mig_keep"] == ["ft90m", "std"], "gespeicherter Typ bleibt (%s)" % R["mig_keep"])
    print("5  Einstellungen, Texte, Anleitung")
    ok(R["choices"] == ["std", "ft90m", "custom"], "3 Vorlagen, keine eigene für 270° / 360° (%s)" % R["choices"])
    ok(R["vis_tk"] == [True, True, False, False, False, False, True],
       "Fenster: Felder nur bei «eigener» (Standard / FT90M versteckt, eigener sichtbar, Typ und alte Felder immer) (%s)" % R["vis_tk"])
    ok(R["vis_rebuild"] == ["pan_servo_type", "tilt_servo_type"] and R["vis_web"], "Typ-Wechsel baut das Fenster neu, Webseite blendet ein / aus")
    ok(all(R["sub"][k] == "servotype" for k in ("pan_servo_type", "tilt_servo_type", "pan_servo_deg", "tilt_servo_max_us"))
       and R["sub"]["pan_servo_range"] == "limits", "Unterabschnitt «Servo-Typ ▸», «Drehbereich» bleibt bei «Grenzen» (%s)" % R["sub"])
    s = R["specs"]
    ok(s == {"pan_servo_min_us": [400, 1500], "pan_servo_max_us": [1500, 2700], "tilt_servo_deg": [90, 360]}, "Schieber-Grenzen (%s)" % s)
    ok(len(R["schema"]) == 8, "Web-Schema (Experte): 8 Einträge in «Kamera / Servos › Servo-Typ ▸» (%s)" % R["schema"])
    ok(R["deny"], "nur der Administrator (Benutzer, App-Schlüssel, Bedienermodus gesperrt)")
    t = R["tr"]
    ok(t["de"][:2] == ["Schwenk-Servo: Typ", "Neige-Servo: Typ"] and t["de"][3].startswith("eigener"), "Deutsch: %s" % t["de"])
    ok(all(t[L][0] != t["en"][0] and t[L][3] != t["en"][3] for L in ("fr", "it", "rm")), "fr / it / rm übersetzt")
    ok(R["choices_de"] and all(R["help"]), "Anleitung in 5 Sprachen (%s)" % R["help"])
    print("7  Altes Feld «Schwenk-Servo: Drehbereich» nur als Hinweis (4.90.1)")
    m = R.get("moved") or {}
    ok(m.get("de") and m["de"][1] == "→ jetzt unter Servo-Typ" and m["de"][2] == "limits",
       "Webseite: an seiner Stelle «→ jetzt unter Servo-Typ» in «Grenzen & Richtung» (%s)" % m.get("de"))
    ok(all(m.get(L) and m[L][1] and m[L][1] != m["en"][1] for L in ("fr", "it", "rm")) and m.get("en") and m["en"][1] == "→ now under Servo type",
       "Hinweis in 5 Sprachen (%s)" % {L: (m.get(L) or [None, None])[1] for L in m})
    ok(R.get("moved_js"), "Webseite zeichnet statt des Schiebers nur Name + Hinweis")
    ok(R.get("moved_keep") == [[True, ""], 135.0], "Wert bleibt und wirkt weiter (Einstellungs-Datei / API, Standard rechnet mit 270°) (%s)" % R.get("moved_keep"))
    print("6  Fenster (Tkinter)")
    if F is not None:
        own = [x for x in (F.get("custom") or []) if "eigener" in x or "own" in x]
        ok(F.get("std") and not any(", own:" in x or "eigener:" in x for x in F["std"]), "Standard: keine Felder für «eigener» (%s)" % F.get("std"))
        ok(len(own) == 3, "eigener am Schwenken: 3 Felder (Drehbereich, 2 Pulse) (%s)" % own)
        lab = [x for x in (F.get("custom") or []) if x.strip()]          # the empty error line of _build_texts comes first
        ok(lab and lab[0].startswith(("Pan servo: type", "Schwenk-Servo: Typ")), "zuerst die Auswahl, dann die Felder (%s)" % lab[:2])
        ok(F.get("select") == ["custom", 1], "Auswahl «eigener» speichert und baut neu (%s)" % F.get("select"))
        li = F.get("limits") or [[], -1]
        ok(any("→ jetzt unter Servo-Typ" in x and "Drehbereich" in x for x in li[0]) and li[1] == 1,
           "Fenster «Grenzen & Richtung»: Drehbereich nur als Hinweis, kein Schieber dafür (nur Schwenk-Grenze) (%s)" % li)
    print("\n" + ("Servo-Typ-Test OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
