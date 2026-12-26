#!/usr/bin/env python3
"""Test «Akku reicht bis …» (MoveEye Teil 639zzzzzzzzzzzzzzy und die Rechnung in Teil 100; Besitzer 25.12.2026, 12:28, Skizze B samt Sonderfällen).

  A) im eigenen Prozess (gebaute Datei geladen, ohne Hardware und Netz, gestellte Uhr Freitag 22:28, Sonnenaufgang 08:12), die echte Auswertung
     des Geekworm X1206 (BatteryMonitor.ups_x12) mit erfundenen Messwerten:
     - EINE Rechnung bis zur Abschaltgrenze (8 %): Plakette, «Schutz», Nachtprognose, Push «fast leer» und Fenster sagen dieselbe Zeit
       (mit 5.38.0 und älter rot: bis 0 %, Push ohne den gelernten Verbrauch); «Schutz» nennt kurz nach dem Start keine Uhrzeit (vorher rot).
     - jeder Fall der Skizze wörtlich, Zahlen aus dem Bild; keine Uhrzeit bei Schätzung / Start / unklar / kein Akku; nie «reicht» gegen die Nachtprognose.
     - Band, Schalter-Texte, Rechte, fünf Sprachen, Pi-Fenster (mit tkinter und Bildschirm, sonst übersprungen).
  B) --browser: MoveEye (Demo), Handy 390 px und iPad: die Akku-Anzeige und der Knopf in der Karte «Akku» werden WIRKLICH angetippt (mit 5.38.0 rot),
     Schalter schalten wirklich, «Das braucht am meisten» startet zugeklappt, «×», Kacheln unter «Mehr», drei Stile, hell und dunkel, fünf Sprachen.

  python3 werkzeuge/akku_reicht_test.py [--datei X.py] [--browser] [--nur-browser] [--bilder ORDNER]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import nachtstart_test as nt                                       # noqa: E402  (MoveEye starten, Geräte, neueste Datei)

FEHLER = nt.FEHLER
ok = nt.ok

# the X1206 with made-up readings; shared by A and B
KETTE = r'''
from datetime import datetime as _dt
_AR = {"pct": 86, "pld": 0, "rate": None, "watt": 4.5, "n": 99, "now": [2026, 12, 25, 22, 28], "sun": 492, "cfg": {}, "solar": None, "full": None, "off": False}
def _ar_stellen(G, sc):
    """one reading of the board as the test wants it, through the real BatteryMonitor.ups_x12 (and the learning of 639zzzzz)"""
    s = dict(_AR, **sc); C, S = G["CFG"], G["STATE"]
    C.update(dict({"ups_mah": 5000, "ups_shutdown_pct": 8, "ups_on": True}, **s["cfg"]))
    G["sim_now"] = lambda: _dt(*s["now"])
    G["sun_times_here"] = lambda d: (s["sun"], 1000)
    G["is_dark"] = lambda *a, **k: not 8 <= s["now"][3] < 17
    G["BATT_N"]["n"] = s["n"]
    S["solar"] = dict({"on": True, "ok": True}, **s["solar"]) if s["solar"] else {"on": False}
    C["solar_on"] = bool(s["solar"])
    if s["off"]:
        S["battery"] = {"on": False}; return
    A = G["AKL"]; A["loaded"] = True; A["rate_dis"] = s["rate"]; A["rate_t"] = G["akl_now"]() - 60; A["dis"] = []; A["rate_chg"] = None
    bm = _ar_stellen.bm = getattr(_ar_stellen, "bm", None) or G["BatteryMonitor"].__new__(G["BatteryMonitor"])
    bm.watts = lambda: (s["watt"], "pmic")
    if s["pld"] is None: bm.__dict__.pop("_x12src", None)
    bm._low = 0
    for _i in range(4 if s["pld"] is None else 1):
        bm.ups_x12({"v": 3.9 if s["pct"] < 97 else 4.2, "pct": s["pct"], "pld": s["pld"], "chg": 0})
    if s["full"]: S["battery"]["full_min"] = s["full"]
'''

TEIL_A = KETTE + r'''
import json, os, sys
D = sys.argv[1]
G = {"__name__": "mw_ar_test", "__file__": D}
exec(compile(open(D, encoding="utf-8").read(), D, "exec"), G)
C, S = G["CFG"], G["STATE"]
pushes = []
class N:
    def info(self, t, *a, **k): pushes.append(t)
class W: notifier = N()
G["save_settings"] = G["save_settings_now"] = G["akl_save"] = lambda *a, **k: None
C.update(lang="de", eco_on=False, patrol=True, ai_enabled=True, thermal_on=True, thermal_source="senxor", ups_push=True, protect_level="full", batt_warned=True, armed=False)
S["lights"] = {"ir": True}
RATE = 4.5 / 64.8 * 100                                   # %/h: 4,5 W out of 64,8 Wh
out = {"f": {}, "alt": {}}
def stv(lang):
    """the words on the SmallTV page «Battery and power»"""
    w = []; f = G["_stv_fit"]; G["_stv_fit"] = lambda d, t, *a: (w.append(str(t)), f(d, t, *a))[1]
    try: G["stv_render_batt"](lang)
    finally: G["_stv_fit"] = f
    return " | ".join(w)
def fall(name, lang="de", **sc):
    eco = sc.pop("eco", False); pat = sc.pop("patrol", True); C["eco_on"], C["patrol"] = eco, pat
    _ar_stellen(G, sc)
    b = S["battery"]; nf = G["night_forecast"](); a = G["arm_forecast"](lang) or {}
    out["alt"][name] = {"hours": b.get("hours"), "arm": a.get("text"), "arm_ok": a.get("ok"), "have": (nf or {}).get("have_h"), "enough": (nf or {}).get("enough"), "hold": (nf or {}).get("hold"),
                        "est": b.get("est"), "stv": stv(lang), "arm5": [G["arm_forecast_text"](L) for L in ("de", "fr", "it", "rm", "en")]}
    if "ar_state" in G: out["f"][name] = G["ar_state"](lang)
fall("gut", rate=RATE)
fall("knapp", rate=RATE, pct=52)
fall("knapp_eco", rate=RATE, pct=52, eco=True)
fall("knapp_eco_hilft", rate=RATE, pct=71)
fall("start", rate=RATE, n=2)
fall("geschaetzt", rate=None)
fall("geschaetzt_knapp", rate=None, pct=40)
fall("netz", pld=1); fall("netz_start", pld=1, n=1)
fall("solar", pld=1, pct=61, solar={"w": 14.0, "wh": 38.0}, full=180)
fall("laedt", pld=1, pct=61, full=45); fall("sonne", pld=1, pct=61, solar={"w": 6.0, "wh": 3.0})
fall("unklar", pld=None)
fall("kein", off=True)
fall("fast_leer", rate=RATE, pct=9)
fall("tag", rate=4.84, now=[2026, 12, 25, 10, 5], pct=100)
fall("tage", rate=1.5)
fall("ohne_grenze", rate=RATE, cfg={"ups_shutdown_pct": 0})
fall("zellen", rate=RATE, watt=9.0)
fall("patrouille_aus", rate=RATE, patrol=False)
C["ups_shutdown_pct"] = 8
# the powerbank: runs down to 0 %, no «white line»
C["ups_on"] = False; S["battery"] = {"on": True, "src": "estimate", "pct": 80, "watts": 4.0, "use_w": 4.0, "cap_wh": 60.0, "hours": 12.0}; G["BATT_N"]["n"] = 99
if "ar_state" in G:
    out["f"]["bank"] = G["ar_state"]("de"); S["battery"] = {"on": True, "src": "estimate", "pct": None, "watts": 4.0, "use_w": 4.0, "cap_wh": 60.0, "hours": None}; out["f"]["bank_neu"] = G["ar_state"]("de")
# the push «almost empty» says what the badge says (the learned consumption)
G["WATCH_REF"]["w"] = W(); C["batt_warned"] = False; _ar_stellen(G, {"rate": 3.0, "pct": 20, "watt": 9.0}); G["WATCH_REF"]["w"] = None
out["push"] = [pushes, S["battery"]["hours"]]
if "ar_state" in G:
    out["sprachen"] = {}
    for L in ("de", "fr", "it", "rm", "en"):
        out["sprachen"][L] = []
        for sc in ({"rate": RATE}, {"rate": RATE, "pct": 52}, {"n": 1}, {"rate": None}, {"pld": 1}, {"pld": 1, "pct": 61, "solar": {"w": 14.0, "wh": 38.0}, "full": 180}, {"pld": None}, {"off": True}):
            _ar_stellen(G, sc); s = G["ar_state"](L); out["sprachen"][L].append(s["top"]["title"] + " | " + s["top"]["sub"] + s["top"]["line"] + " | " + s["hint"] + " | " + " / ".join(x["t"] + ": " + x["s"] for x in s["sw"] + s["tiles"]))
    _ar_stellen(G, {"rate": RATE})
    R = lambda r, p=None: [[x["k"] for x in G["ar_state"]("de", r, p)[k]] for k in ("sw", "tiles")]
    out["rechte"] = {"admin": R("admin"), "view": R("view"), "settings": R("custom", {"settings", "live"})}
    _ar_stellen(G, {"rate": RATE, "pct": 52}); out["rechte_knopf"] = [G["ar_state"]("de", r)["top"]["btn"] for r in ("admin", "view")]
    S["lights"] = {"ir": True}; C["light_ir_pct"] = 20; out["gedimmt"] = G["ar_uses"]("de"); C["light_ir_pct"] = 100
    # the Pi window (real tkinter): open it from the badge, look, switch, close
    out["fenster"] = None
    if G["GUI_OK"] and os.environ.get("DISPLAY"):
        import tkinter as tk
        root = tk.Tk(); root.geometry("300x100")
        class A2:
            _fbtn, _mix = G["App"]._fbtn, staticmethod(G["App"].__dict__["_mix"].__func__) if isinstance(G["App"].__dict__["_mix"], staticmethod) else G["App"]._mix
            _btn2 = G["App"]._btn2
            seiten = []
            def _open_page(self, p): self.seiten.append(p)
        app = A2(); app.root = root; out["fenster"] = {}
        def texte(w):
            r = []
            for ch in w.winfo_children():
                try: r.append(str(ch.cget("text")))
                except Exception: pass
                if ch.winfo_class() == "Canvas": r += [ch.itemcget(i, "text") for i in ch.find_all() if ch.type(i) == "text"]
                r += texte(ch)
            return r
        for n, sc in (("gut", {"rate": RATE}), ("knapp", {"rate": RATE, "pct": 52}), ("kein", {"off": True}), ("unklar", {"pld": None})):
            C["eco_on"] = False; _ar_stellen(G, sc); w = G["ar_tk_open"](app); w.update(); w.update()
            t = texte(w); d = {"t": t}
            out["fenster"][n] = d
            if os.environ.get("MW_AR_BILDER"):
                try:
                    from PIL import ImageGrab
                    w.lift(); w.update(); ImageGrab.grab((w.winfo_rootx(), w.winfo_rooty(), w.winfo_rootx() + w.winfo_width(), w.winfo_rooty() + w.winfo_height()), xdisplay=os.environ["DISPLAY"]).save(os.path.join(os.environ["MW_AR_BILDER"], "fenster_%s.png" % n))
                except Exception as e: d["bild"] = repr(e)
            w.destroy()
        _ar_stellen(G, {"rate": RATE, "pct": 52}); w = G["ar_tk_open"](app); w.update()
        def alle(x): return [x] + [y for ch in x.winfo_children() for y in alle(ch)]
        def druck(text): [x for x in alle(w) if x.winfo_class() == "Label" and str(x.cget("text")).startswith(text)][0].event_generate("<Button-1>"); w.update()
        druck("Stromsparmodus einschalten"); out["fenster"]["eco"] = C["eco_on"]
        zu = "KI-Erkennung" not in texte(w); druck("Das braucht am meisten"); out["fenster"]["klappt"] = [zu, "KI-Erkennung" in texte(w)]
        druck("Strom-Rechner"); out["fenster"]["rechner"] = [app.seiten, bool(app._ar_top.winfo_exists())]
print("ERG " + json.dumps(out, ensure_ascii=False)); sys.stdout.flush(); os._exit(0)
'''


def python_tk():
    """a python with tkinter and what MoveEye needs (the Pi has one); None = the window is skipped"""
    for p in (os.environ.get("MW_TK_PYTHON") or sys.executable, "/usr/bin/python3", "/usr/bin/python3.12", "/usr/bin/python3.11", "/usr/bin/python3.13"):
        try:
            if subprocess.run([p, "-c", "import tkinter, PIL.ImageTk, cv2, flask, numpy"], capture_output=True, timeout=60).returncode == 0:
                return p
        except (OSError, subprocess.TimeoutExpired):
            pass
    return None


def teil_a(datei, tmp, bilder):
    print("A) eine Rechnung, die Fälle der Skizze", flush=True)
    pt = python_tk(); cmd = [pt or sys.executable, "-c", TEIL_A, datei]
    env = dict(os.environ, MOTIONWATCH_HOME=os.path.join(tmp, "a"))
    if pt and not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x1000x24"] + cmd
    if bilder:
        os.makedirs(bilder, exist_ok=True); env["MW_AR_BILDER"] = bilder
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=400, env=env, cwd=tmp)
    z = [x for x in r.stdout.splitlines() if x.startswith("ERG ")]
    if not z:
        ok(False, "Teil A lief nicht durch:\n" + (r.stdout + r.stderr)[-3000:]); return
    e = json.loads(z[0][4:]); a, f = e["alt"], e["f"]
    # ---- one calculation (these lines also run with an older file and are red there)
    ok(a["gut"]["hours"] == a["gut"]["have"] == 11.2, "86 %% bei 4,5 W: Plakette und Nachtprognose rechnen bis 8 %% (%s h / %s h, erwartet 11.2)" % (a["gut"]["hours"], a["gut"]["have"]))
    ok("bis morgen 09:40" in str(a["gut"]["arm"]), "«Schutz» sagt dieselbe Zeit: %s" % a["gut"]["arm"])
    ok(a["start"]["arm"] == "Akku 86 % · rechnet noch …" and a["start"]["arm_ok"], "«Schutz» kurz nach dem Start ohne Uhrzeit: %s" % a["start"]["arm"])
    ok(a["ohne_grenze"]["hours"] == 12.4, "Grenze 0 %% (nie ausschalten): bis 0 %% (%s h)" % a["ohne_grenze"]["hours"])
    ok(a["zellen"]["hours"] == 11.2, "gemessen geht vor dem Verbrauch des Augenblicks (%s h)" % a["zellen"]["hours"])
    # ---- only estimated: «geschätzt» instead of a time (Besitzer 26.12.2026; red before)
    ok(a["geschaetzt"]["arm"] == "Akku 86 % · geschätzt" and a["geschaetzt"]["arm_ok"], "«Schutz» erst geschätzt: %s" % a["geschaetzt"]["arm"])
    ok(a["geschaetzt_knapp"]["arm"] == "Akku 40 % · geschätzt · Besser jetzt laden" and a["geschaetzt_knapp"]["arm5"][0].startswith("⚠ ") and not a["geschaetzt_knapp"]["arm_ok"], "geschätzt und zu knapp: die Warnung bleibt: %s" % a["geschaetzt_knapp"]["arm5"][0])
    ok(all(a[n]["est"] is True for n in ("geschaetzt", "geschaetzt_knapp", "start")) and all(a[n]["est"] is False for n in ("gut", "knapp", "netz", "unklar", "tage")), "Plakette: «geschätzt» nur, solange nicht gemessen ist (%s)" % {n: a[n]["est"] for n in a})
    ok(all("geschätzt" in a[n]["stv"] and " h " not in a[n]["stv"] for n in ("geschaetzt", "start")) and "11 h 12 min" in a["gut"]["stv"] and "geschätzt" not in a["gut"]["stv"], "SmallTV: %s || %s" % (a["geschaetzt"]["stv"], a["gut"]["stv"]))
    for n in ("geschaetzt", "geschaetzt_knapp"):
        ok(len(set(a[n]["arm5"])) == 5 and not any(re.search(r"\d\d:\d\d|\d ?h\b|\{", x) for x in a[n]["arm5"]), "«Schutz» in fünf Sprachen ohne Uhrzeit: %s" % a[n]["arm5"])
    p, h = e["push"]; ok(h == 4.0 and len(p) == 1 and "4.0 h" in p[0], "Push «fast leer» = Plakette (%s h): %s" % (h, p))
    if not f:
        ok(False, "das Fenster «Akku reicht bis …» fehlt in dieser Datei"); return
    T = lambda n: f[n]["top"]; t = T("gut")
    ok(t["big"] and t["title"] == "Reicht etwa bis Samstag,\u00a009:40" and t["line"] == "Länger als bis Sonnenaufgang (08:12)" and t["okl"] and f["gut"]["date"] == "Freitag, 22:28", "Skizze B: %s · %s" % (t["title"], t["line"]))
    ok(f["gut"]["hint"] == "Gerechnet mit dem Verbrauch der letzten Stunde, jetzt 4,5 W. Bei 8 % (weisse Linie) schaltet MoveEye sauber aus." and f["gut"]["lim"] == 8 and f["gut"]["pct"] == 86, f["gut"]["hint"])
    s = f["gut"]["sw"]; ok([x["k"] for x in s] == ["eco_on", "patrol"] and [x["on"] for x in s] == [False, True] and s[0]["t"] == "Stromsparmodus" and s[0]["s"] == "etwa 2 bis 3 Std. mehr, wenn es ruhig ist"
                           and s[1]["t"] == "Patrouille" and s[1]["s"] == "ausschalten bringt etwa 1 Std.", "nur zwei Schalter: %s" % [x["s"] for x in s])
    ok([(u["n"], u["w"]) for u in f["gut"]["use"]] == [("KI-Erkennung", "etwa 1,2 W"), ("Infrarotlicht", "etwa 0,6 W"), ("Patrouille", "etwa 0,5 W"), ("Wärmebild", "etwa 0,4 W")], "«Das braucht am meisten»: %s" % f["gut"]["use"])
    ok([(x["t"], x["s"]) for x in f["gut"]["tiles"]] == [("Akku", "alle Einstellungen"), ("Strom-Rechner", "ausprobieren"), ("Solarpanel", "aus"), ("Schlafen", "und Wecken")], "«Mehr»: vier Kacheln %s" % [x["s"] for x in f["gut"]["tiles"]])
    x = f["gut"]["tx"]; ok([x[k] for k in ("title", "night", "lasts", "unsure", "sunrise", "longer", "most", "more", "note")] == ["Akku reicht bis …", "Heute Nacht", "Akku reicht", "unsicher", "Sonnenaufgang", "Damit es länger reicht", "Das braucht am meisten",
                           "Mehr", "Richtwerte. Gemessen wird nur der ganze Verbrauch. Pi und Kamera brauchen den Rest."], "alle Überschriften wie im Bild")
    b = f["gut"]["band"]; ok([q[1] for q in b["ticks"]] == ["22", "00", "02", "04", "06", "08", "10", "12"] and b["sunt"] == "08:12" and b["a"] < b["sun"] < b["b"] < b["c"] < 1 and abs(b["c"] * 14 - 12.6) < 0.1, "Band 22 bis 12 Uhr, Verlauf nach dem Sonnenaufgang: %s" % b)
    t = T("knapp"); ok((t["title"], t["sub"], t["tone"], t["btn"]) == ("Reicht etwa bis 04:50", "Sonnenaufgang ist um 08:12. Mit Stromsparen reicht es etwa bis 06:20. Besser jetzt laden.", "r", "eco") and f["knapp"]["tx"]["eco"] == "Stromsparmodus einschalten",
                       "reicht nicht bis zum Morgen: %s – %s" % (t["title"], t["sub"]))
    ok(f["knapp"]["band"]["b"] < f["knapp"]["band"]["sun"] and a["knapp"]["enough"] is False and "04:50" in a["knapp"]["arm"], "Band endet vorher, «Schutz»: %s" % a["knapp"]["arm"])
    t = T("knapp_eco"); ok(t["btn"] == "" and "Mit Stromsparen" not in t["sub"] and t["sub"].endswith("Besser jetzt laden.") and f["knapp_eco"]["sw"][0]["s"] == "spart, solange es ruhig ist", "Stromsparen ist schon an: %s" % t["sub"])
    t = T("knapp_eco_hilft"); ok(t["btn"] == "eco" and "Mit Stromsparen reicht es etwa bis 09:" in t["sub"] and "laden" not in t["sub"], "Stromsparen genügt: %s" % t["sub"])
    t = T("start"); ok((t["title"], t["sub"]) == ("Rechnet noch …", "Akku 86 %. Die erste Schätzung kommt nach etwa einer Minute."), "kurz nach dem Start: %s" % t["sub"])
    t = T("geschaetzt"); ok((t["title"], t["sub"], t["tone"]) == ("Reicht grob bis Samstagmorgen", "Erst geschätzt. Genauer wird es nach etwa einer Stunde auf Akku.", "o"), "noch nichts gemessen: %s" % t["title"])
    t = T("geschaetzt_knapp"); ok(t["title"] == "Reicht grob bis Samstag früh" and "Besser jetzt laden." in t["sub"] and t["btn"] == "eco" and t["tone"] == "r", "geschätzt und zu knapp: %s – %s" % (t["title"], t["sub"]))
    t = T("netz"); ok((t["title"], t["sub"], t["tone"]) == ("Am Netz, Akku 86 %", "Ohne Netz würde er etwa 11 Std. reichen.", "g"), "am Netz: %s" % t["sub"]); ok(T("netz_start")["sub"] == "", "am Netz kurz nach dem Start: keine Stunden")
    t = T("solar"); ok((t["title"], t["sub"], t["ic"]) == ("Lädt, voll in etwa 3 Std.", "Akku 61 %. Vom Panel kommen gerade 14 W, heute bisher 38 Wh.", "sun") and f["solar"]["tiles"][2]["s"] == "heute 38 Wh", "lädt mit Solar: %s" % t["sub"])
    t = T("laedt"); ok(t["title"] == "Lädt, voll in etwa 40 Min." and "Panel" not in t["sub"] and t["ic"] == "plug", "lädt am Netzteil: %s – %s" % (t["title"], t["sub"]))
    t = T("sonne"); ok(t["title"] == "Lädt" and "gerade 6 W" in t["sub"], "Solar, Dauer noch unbekannt: %s – %s" % (t["title"], t["sub"]))
    t = T("unklar"); ok((t["title"], t["sub"]) == ("Netz oder Akku? Unklar", "Akku 86 %. MoveEye kann nicht lesen, ob ein Netzteil dran ist. Darum keine Uhrzeit."), "Stromquelle nicht lesbar: %s" % t["sub"])
    t = T("kein"); ok((t["title"], t["sub"], t["btn"], f["kein"]["tx"]["setup"]) == ("Kein Akku erkannt", "Darum gibt es keine Prognose.", "setup", "Akku einrichten") and f["kein"]["hint"] == "", "kein Akku: %s" % t["sub"])
    t = T("fast_leer"); ok(t["title"] == "Der Akku ist fast leer" and t["tone"] == "r", "fast an der Grenze: %s" % t["sub"])
    t = T("tag"); ok(t["big"] and not t["okl"] and t["line"] == "Sonnenaufgang ist um 08:12." and a["tag"]["enough"], "am Tag, für die Nacht genug, aber nicht bis zum nächsten Morgen: kein grünes Zeichen (%s · %s)" % (t["title"], t["line"]))
    ok(T("tage")["title"] == "Reicht etwa 2 Tage" and f["tage"]["band"]["b"] == 1, "sehr lange: %s" % T("tage")["title"])
    ok("sauber aus" not in f["ohne_grenze"]["hint"] and f["ohne_grenze"]["lim"] == 0, "Grenze 0: keine weisse Linie"); ok(f["patrouille_aus"]["sw"][1]["s"] == "aus" and not any(u["n"] == "Patrouille" for u in f["patrouille_aus"]["use"]), "Patrouille aus")
    for n in ("start", "geschaetzt", "geschaetzt_knapp", "netz", "unklar", "kein", "solar", "fast_leer", "bank", "bank_neu"):
        ok(f[n]["band"] is None and "etwa bis" not in T(n)["title"] + T(n)["sub"], "%s: keine Uhrzeit, kein Band" % n)
    ok(T("bank")["title"] == "Reicht grob bis Samstagmorgen" and f["bank"]["lim"] == 0 and "Kapazität" in T("bank")["sub"], "Powerbank: %s – %s" % (T("bank")["title"], T("bank")["sub"])); ok(T("bank_neu")["title"] == "Ladestand unbekannt", "Powerbank noch nicht «voll» gemeldet")
    for i in range(8):
        v = [e["sprachen"][L][i] for L in ("de", "fr", "it", "rm", "en")]; ok(len(set(v)) == 5 and not any("{" in q for q in v), "fünf Sprachen: %s" % " · ".join(q[:46] for q in v))
    ok(e["rechte"]["view"] == [[], []] and e["rechte"]["admin"][0] == ["eco_on", "patrol"] and "calc" not in e["rechte"]["settings"][1] and "sleep" not in e["rechte"]["settings"][1] and e["rechte"]["settings"][0] == ["eco_on", "patrol"], "Rechte wie bisher: %s" % e["rechte"])
    ok(e["rechte_knopf"] == ["eco", ""], "ohne Recht kein Knopf «Stromsparmodus einschalten»"); ok(("Infrarotlicht", "etwa 0,1 W") in [(u["n"], u["w"]) for u in e["gedimmt"]], "gedimmtes Licht zählt weniger")
    w = e["fenster"]
    if w is None:
        print("   übersprungen: Pi-Fenster (kein Python mit tkinter und Bildschirm)"); return
    ok(all(x in w["gut"]["t"] for x in ("×", "86 %", "Freitag, 22:28", "Reicht etwa bis Samstag,\u00a009:40", "✓ Länger als bis Sonnenaufgang (08:12)", "Heute Nacht", "08:12 Sonnenaufgang", "unsicher", "Damit es länger reicht", "Mehr")), "Pi-Fenster: gleicher Inhalt, «×»")
    ok("Stromsparmodus einschalten" in w["knapp"]["t"] and "Akku einrichten" in w["kein"]["t"] and any("Unklar" in x for x in w["unklar"]["t"]), "Pi-Fenster: Sonderfälle")
    ok(w["eco"] is True and w["klappt"] == [True, True] and w["rechner"] == [["/tools#pow"], False], "Pi-Fenster: Knopf schaltet, «Das braucht am meisten» startet zu und klappt auf, Kachel öffnet: %s" % w["rechner"])


# ---- B) the browser ------------------------------------------------------------------------------------------------------------
WRAP = r"""
import json, os, sys, time
D = sys.argv[1]
src = open(D, encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
patch = '''
@@KETTE@@
BatteryMonitor.loop = lambda self: None                    # only the test feeds the board
def _ar_futter():
    alt = None
    while True:
        try:
            sc = json.load(open(os.environ["MW_NS_SCENE"])); _ar_stellen(globals(), sc)
        except Exception as e:
            if str(e) != alt: alt = str(e); print("FUTTER", repr(e), flush=True)
        time.sleep(0.3)
threading.Thread(target=_ar_futter, daemon=True).start()
'''
src = src[:i] + patch + src[i:]
sys.argv = [D] + sys.argv[2:]
exec(compile(src, D, "exec"), {"__name__": "__main__", "__file__": D})
""".replace("@@KETTE@@", KETTE.replace("\\", "\\\\"))
RATE = 4.5 / 64.8 * 100
TITEL = {"de": "Reicht etwa bis Samstag", "fr": "Tient environ jusqu’à samedi", "it": "Dura circa fino a sabato", "rm": "Tegna radund fin sonda", "en": "Lasts until about Saturday"}


def seite(br, mw, geraet="handy", hell=True, stil="kacheln", lang="de", pfad="/protect"):
    vp, dpr = nt.GERAETE[geraet]
    mw.api("/api/ui", {"set": {"mw-lang": lang, "mw-stil": stil, "mw-theme": "light" if hell else "dark"}})
    ctx = br.new_context(viewport=vp, device_scale_factor=dpr, is_mobile=True, has_touch=True, locale="de-CH", color_scheme="light" if hell else "dark", http_credentials={"username": "admin", "password": nt.PW})
    ctx.add_init_script("try { localStorage.setItem('mw-stil', '%s'); localStorage.setItem('mw-theme', '%s'); localStorage.setItem('mw-lang', '%s'); } catch (e) {}" % (stil, "light" if hell else "dark", lang))
    pg = ctx.new_page(); pg.fehler = []; pg.on("pageerror", lambda e: pg.fehler.append(str(e)))
    pg.goto(mw.base + pfad, wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
    ruhe(pg)
    return pg


def ruhe(pg):
    pg.evaluate("() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }")


def tipp(pg, sel):
    """a real tap; the tour of MoveEye (a layer over the page) is put away first"""
    ruhe(pg); pg.locator(sel).first.tap()


def anzeige(pg):
    """the real way: a finger on the battery badge (on the phone the one status line opens first)"""
    ruhe(pg); b = pg.locator("#b-batt")
    if not b.is_visible():
        pg.locator("#mwb-sum").tap(); pg.wait_for_timeout(600)
    b.tap()


def warte(pg, k, s=20):
    try:
        pg.wait_for_function("k => { const x = document.querySelector('#ar-top'); return x && x.dataset.k === k && x.getClientRects().length; }", arg=k, timeout=s * 1000)
        pg.wait_for_timeout(450)
        return pg.locator("#ar-top").inner_text().replace("\n", " / ")
    except Exception:
        return ""


def teil_b(datei, tmp, bilder):
    print("B) die Akku-Anzeige und die Karte werden wirklich angetippt", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    nt.WRAP = WRAP
    cfg = {"theme": "light", "patrol": True, "eco_on": False, "ai_enabled": True, "batt_save_on": False, "simple": False, "ui_simple": False}
    gut = {"rate": RATE}
    mw = nt.MoveEye(datei, tmp, "b1", cfg, gut)
    bild = lambda pg, n, **k: pg.screenshot(path=os.path.join(bilder, n), **k)
    zu = lambda pg: pg.evaluate("() => !document.querySelector('#ar-body')")
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            pg = seite(br, mw); anzeige(pg); t = warte(pg, "measured")
            ok("Reicht etwa bis Samstag" in t and "Länger als bis Sonnenaufgang (08:12)" in t, "Tipp auf die Akku-Anzeige öffnet «Akku reicht bis …»: %s" % t)
            if not t:
                print("   (alte Fassung: hinter der Anzeige liegt nichts)"); br.close(); return
            ok(pg.locator(".fx-win .fx-bar b").inner_text() == "Akku reicht bis …" and pg.locator(".fx-win .fx-x").is_visible() and pg.locator("#ar-top .ar-kopf svg").is_visible() and pg.locator("#ar-band svg").is_visible(), "Titel, «×», grosser Akku, Band")
            ok(pg.evaluate("() => getComputedStyle(document.querySelector('.fx-win .fx-ic svg path')).fill") == "none", "Symbol neben dem Titel als Strich gezeichnet")
            ok(pg.evaluate("() => { const d = document.querySelector('#ar-use'); return !!d && !d.open; }"), "«Das braucht am meisten» startet zugeklappt")
            ok(pg.evaluate("() => document.documentElement.scrollWidth") <= 390, "keine waagrechte Bildlaufleiste"); bild(pg, "handy_hell.png")
            tipp(pg, "#ar-sum"); ok(pg.locator("#ar-use .ar-z").first.is_visible() and "Richtwerte" in pg.locator("#ar-use").inner_text(), "Tippen klappt es auf")
            pg.wait_for_timeout(5600); ok(pg.evaluate("() => document.querySelector('#ar-use').open"), "bleibt beim Auffrischen offen"); pg.locator("#ar-ka, .ar-ka").first.scroll_into_view_if_needed(); bild(pg, "handy_hell_unten.png")
            tipp(pg, "#ar-eco_on"); pg.wait_for_function("() => document.querySelector('#ar-eco_on').getAttribute('aria-checked') === 'true'", timeout=15000)
            ok(mw.api("/api/state")["cfg"]["eco_on"] is True, "Schalter Stromsparmodus schaltet wirklich ein")
            tipp(pg, "#ar-patrol"); pg.wait_for_function("() => document.querySelector('#ar-patrol').getAttribute('aria-checked') === 'false'", timeout=15000)
            ok(mw.api("/api/state")["cfg"]["patrol"] is False, "Schalter Patrouille schaltet wirklich aus")
            tipp(pg, ".fx-win .fx-x"); pg.wait_for_timeout(600); ok(zu(pg), "«×» schliesst")
            mw.api("/api/set", {"key": "eco_on", "value": False}); mw.api("/api/set", {"key": "patrol", "value": True})
            mw.bild({"rate": RATE, "pct": 52}); pg.wait_for_timeout(2500); anzeige(pg); t = warte(pg, "measured")
            ok("Reicht etwa bis 04:50" in t and "Stromsparmodus einschalten" in t, "reicht nicht bis zum Morgen: %s" % t); bild(pg, "sonderfall_knapp.png")
            tipp(pg, "#ar-btn"); pg.wait_for_function("() => !document.querySelector('#ar-btn')", timeout=15000)
            ok(mw.api("/api/state")["cfg"]["eco_on"] is True, "«Stromsparmodus einschalten» schaltet wirklich"); mw.api("/api/set", {"key": "eco_on", "value": False})
            for k, sc in (("settling", {"rate": RATE, "n": 2}), ("estimate", {"rate": None}), ("mains", {"pld": 1}), ("charging", {"pld": 1, "pct": 61, "solar": {"w": 14.0, "wh": 38.0}, "full": 180}), ("unclear", {"pld": None}), ("none", {"off": True})):
                mw.bild(sc); t = warte(pg, k); ok(bool(t) and pg.locator("#ar-band").count() == 0, "offenes Fenster wechselt von selbst: %s" % t); bild(pg, "sonderfall_%s.png" % k)
            tipp(pg, "#ar-btn"); pg.wait_for_timeout(6000); ruhe(pg)
            ok("/settings" in pg.url and pg.locator("#ar-open").is_visible(), "«Akku einrichten» öffnet die Karte «Akku» (%s)" % pg.url.split("/")[-1])
            # the second way in: the card «Akku»; × goes back to the card
            ok(pg.locator("#ar-open").inner_text().strip().endswith("Akku reicht bis … ›"), "Knopf in der Karte: %s" % pg.locator("#ar-open").inner_text()); bild(pg, "karte.png")
            mw.bild(gut); tipp(pg, "#ar-open"); t = warte(pg, "measured"); ok("09:40" in t, "Karte «Akku» › «Akku reicht bis …»: %s" % t); bild(pg, "aus_karte.png")
            tipp(pg, "#ar-t-batt"); pg.wait_for_timeout(700); ok(zu(pg) and pg.locator("#ar-open").is_visible(), "Kachel «Akku» führt zurück zur Karte")
            tipp(pg, "#ar-open"); warte(pg, "measured"); tipp(pg, ".fx-win .fx-x"); pg.wait_for_timeout(700)
            ok(zu(pg) and pg.locator("#ar-open").is_visible() and pg.locator("#batt-line").is_visible(), "«×» führt zurück zur Karte, alles Bisherige ist da"); ok(not pg.fehler, "keine Fehler auf der Seite %s" % pg.fehler[:2])
            for kachel, ziel in (("solar", "Solar"), ("sleep", "Power")):
                tipp(pg, "#ar-open"); warte(pg, "measured"); tipp(pg, "#ar-t-" + kachel); pg.wait_for_timeout(3000)
                try:
                    pg.wait_for_selector("#ms-page.fx-win", timeout=25000)
                except Exception:
                    pass
                ruhe(pg)
                ok(ziel in pg.url and pg.locator("#ms-page.fx-win").count() == 1, "Kachel «%s» öffnet ihre Einstellungen (%s)" % (kachel, pg.url.split("/")[-1]))
                pg.goto(mw.base + "/more"); pg.goto(mw.base + "/settings#s=batt", wait_until="domcontentloaded"); pg.wait_for_timeout(6000); ruhe(pg)
            tipp(pg, "#ar-open"); warte(pg, "measured"); tipp(pg, "#ar-t-calc"); pg.wait_for_timeout(5000); ok("/tools" in pg.url and pg.locator("#p-parts").is_visible(), "Kachel «Strom-Rechner»")
            ok(not pg.fehler, "keine Fehler auf der Seite %s" % pg.fehler[:2]); pg.context.close()
            # the link of «Neu in dieser Version» opens the window by itself; × = back on the settings
            for g in ("handy", "ipad"):
                pg = seite(br, mw, g, pfad="/settings?akku=1"); warte(pg, "measured")
                auf = pg.locator("#ar-body").count() == 1 and pg.locator("#ar-body h2").first.is_visible()
                pg.evaluate("() => MWFX.back()"); pg.wait_for_timeout(1500)
                ok(auf and pg.locator("#ar-body").count() == 0 and "/settings" in pg.url and not pg.fehler, "%s: Link /settings?akku=1 öffnet das Fenster von selbst, geschlossen bleibt es zu" % g); pg.context.close()
            # the badge while only estimated: «geschätzt», no hours; measured: the hours again
            for lang, w in (("de", "geschätzt"), ("fr", "estimé"), ("it", "stimato"), ("rm", "stimà"), ("en", "estimated")):
                mw.bild({"rate": None}); pg = seite(br, mw, "handy", False, "classic", lang, "/")
                try:
                    pg.wait_for_function("w => document.querySelector('#b-batt').textContent.includes(w)", arg=w, timeout=15000)
                except Exception:
                    pass
                t = pg.evaluate("() => document.querySelector('#b-batt').textContent"); z = pg.evaluate("() => { const e = document.querySelector('#mwb-sum'); return [e ? e.innerText.replace(/\\s+/g, ' ') : '', document.documentElement.scrollWidth, e ? e.querySelector('.mws-msg').clientWidth : 0]; }")
                ok(z[2] >= 74 or lang != "de", "Handyzeile: «3 Probleme» daneben bleibt lesbar (%d px)" % z[2])
                ok(t == "🔋 86 % · " + w and z[1] <= 390, "Plakette %s: «%s», Zeile am Handy «%s»" % (lang, t, z[0]))
                if lang == "de":
                    bild(pg, "plakette_geschaetzt.png"); mw.bild(gut)
                    pg.wait_for_function("() => document.querySelector('#b-batt').textContent.includes('11 h')", timeout=15000); ok(True, "gemessen: Plakette zeigt wieder die Stunden")
                pg.context.close()
            mw.bild(gut)
            for g, hell, stil, lang in (("handy", False, "kacheln", "de"), ("ipad", True, "kacheln", "de"), ("handy", True, "classic", "fr"), ("handy", False, "classic", "it"), ("handy", True, "apple", "rm"), ("ipad", False, "apple", "en")):
                pg = seite(br, mw, g, hell, stil, lang, "/"); anzeige(pg); n = "%s_%s_%s_%s" % (g, "hell" if hell else "dunkel", stil, lang); t = warte(pg, "measured")
                ok(TITEL[lang] in t, n + ": " + t[:90])
                m = pg.evaluate("""() => { const b = document.querySelector('#ar-body'); return [b.scrollWidth <= b.clientWidth + 1, [...b.querySelectorAll('button,summary,.ar-ka a')].filter(x => x.getBoundingClientRect().height < 43.9).map(x => x.id)]; }""")
                ok(m == [True, []] and not pg.fehler, n + ": passt in die Breite, Tippflächen ab 44 px %s %s" % (m, pg.fehler[:1])); bild(pg, n + ".png"); pg.context.close()
            br.close()
    finally:
        mw.stop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=nt.neueste())
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur-browser", action="store_true")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="akku_reicht_")
    try:
        if not a.nur_browser:
            teil_a(os.path.abspath(a.datei), tmp, a.bilder)
        if a.browser or a.nur_browser:
            teil_b(os.path.abspath(a.datei), tmp, a.bilder or "/tmp/akku_reicht")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("ROT: %d Fehler" % len(FEHLER) if FEHLER else "GRÜN", flush=True)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
