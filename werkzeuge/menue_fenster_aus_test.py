#!/usr/bin/env python3
"""Test «MoveEye aufräumen», Pi-Fenster wie die Webseite (Besitzer 30.12.2026, Freigabe moveeye-4; Teile 639zzzg, 639zzzzzzzzzzzzzy, 570).

  A) EIN ZUSTAND (ohne Bildschirm, mit node): die Tabelle des Fensters (MS_TK_Z) und die der Webseite (ST in MS_JS) bekommen dieselben
     zufälligen Werte und müssen dasselbe sagen: Wort, Farbe, «aus». Dazu: gleiche Zeilen, Hauptschalter und zusammengelegte Zeilen.
  B) DAS ECHTE FENSTER (tkinter unter Xvfb), in allen drei Stilen, Einstellungen und Schutz:
     1. Fach «Ausgeschaltet» zuunterst in jeder Gruppe, zu, mit der richtigen Anzahl; Antippen zeigt genau, was aus ist; nichts fehlt
     2. aus heisst kurz: nur Hauptschalter und ein Satz; einschalten klappt den Rest auf, die Werte sind noch da; ausschalten macht es kurz
     3. nichts springt: die Zeile bleibt am Ort, erst beim nächsten Öffnen des Reiters wandert sie
     4. eine Zeile für Regen/Wind/Schwachlicht und für Status-/Lade-LED; ein Sprung zu «Wind» öffnet sie
     5. die Suche zeigt auch, was im Fach liegt, und öffnet das Thema ganz

  python3 werkzeuge/menue_fenster_aus_test.py [--datei X.py] [--bilder ORDNER] [--faelle N]
"""
import argparse
import glob
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(b, was):
    print(("  ok     " if b else "  FEHLER ") + was, flush=True)
    if not b:
        FEHLER.append(was)


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def laden(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_menue_")
    sys.argv = [datei]
    ns = {"__name__": "mw_menue", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


# ---- A) both tables with the same values ------------------------------------------------------------------------------------------
B, OFF = [True, False], ["off", None, ""]
C_WERTE = dict({k: B for k in ("detection_on", "track_person", "kopf_on", "patrol", "timelapse_on", "zf_on", "ai_enabled", "thermal_on", "thermal_alarm", "car_filter", "wind_auto", "rain_auto", "rain_mode",
                               "nightvision", "nightvision_auto", "lowlight_auto", "auto_tune", "wake_on", "wake_light", "clap_on", "sneeze_on", "led_on", "cled_on", "stv_on", "btn_on", "qrk_on", "mk_on",
                               "flipper_on", "fuehrer_on", "gl_on", "relays_on", "sens_on", "storm_on", "storm_forecast", "gpsmod_on", "eco_on", "solar_on", "web_stream", "mqtt_on", "tausch_on", "notify_on",
                               "record", "report_on", "tamper_on", "tamper_motion", "tamper_power", "refscan_on_arm")},
               audio_in=["", "default"], siren_on=["off", "", "all", "person"], sensors=[[], [1], [1, 2]], update_mode=["auto", "dev", "off", "", "x"], update_url=["", " ", "https://x"], refscan_every=[0, 0.0, 5],
               backup_type=["off", "", "usb"], **{"deter_%s_act" % g: ["off", "", "sound", "light", "both"] for g in ("person", "big", "small", "warm")})
S_WERTE = dict(source_label=["", "Demo"], source_status=["connected", "failed", ""], extra=[[], [1], [1, 2]], servo_backend=["none", "", "pca"], servo=[{"estop": False}, {"estop": True}], audio=[{}, {"spk": True}, {"mic": True}],
               mover=[{"hw": True, "sim": False}, {"hw": False, "sim": False}], det_profile=[None, {"id": "nacht", "why": ""}, {"id": "", "why": ""}], ai_status=["ok", "no model file", ""], thermal=["connected", "off"],
               soundev=[{}, {"spk": True}, {"runtime": False}, {"spk_sim": True}], led=[None, {"hw": "none"}, {"hw": "pca"}], cled=[None, {"hw": "none"}, {"hw": "pca"}],
               light_cfg=[{"white": "off", "ir": "off", "white_out": "", "ir_out": ""}, {"white": "auto", "ir": "off", "white_out": "", "ir_out": ""}, {"white": "on", "ir": "off", "white_out": "pca", "ir_out": ""},
                          {"white": "off", "ir": "off", "white_out": "", "ir_out": "pca"}],
               storm=[None, {"p": None, "meter_ok": False}, {"p": 950.0}, {"p": None, "fc": 40}, {"p": None, "meter_ok": True}], gpsmod=[{"status": "off"}, {"status": "fix"}, {"status": "searching (3)"}],
               battery=[{}, {"on": True, "pct": 12.5}, {"on": True, "pct": 28.4, "src": "ups", "on_battery": True}, {"on": True, "pct": 8, "charging": True}, {"on": True, "pct": 50, "unclear": True}, {"on": True, "pct": 77, "src": "ups"}],
               eco=["off", "saving", "awake"], solar=[None, {"on": True, "ok": True}, {"on": True, "ok": False}], cpu=[None, 12.5, 70, 91.2], time_status=["ok", "bad", ""], hotspot=[{}, {"on": True}],
               wifi=[None, {"connected": True}, {"connected": False}], guest=[{}, {"active": True}], mqtt=[{"status": "connected"}, {"status": "off"}], pw_set=B, update_new=[{}, {"version": "9.9.9"}],
               notify_status=["ok", "off", "paused", "quiet hours", ""], tamper=[None, {"sensor": True}, {"sensor": False}], backup_status=["", "ok", "⚠ x"], presence=["here", "away", "unknown", ""], camping=B,
               zst=[{}, {"stv": True, "btn": False, "flp": True, "pad": {"on": True, "ok": False}, "hk": {"on": True, "ok": True}, "cloud": {"on": False, "ok": False}, "guide": False},
                    {"stv": False, "btn": True, "flp": False, "pad": {"on": False, "ok": False}, "hk": {"on": False, "ok": False}, "cloud": {"on": True, "ok": False}, "guide": True}])
J_WERTE = {"relays": [[], [{"mode": "off"}], [{"mode": "alarm"}, {"mode": "off"}], [{}]], "schedules": [[], [{"enabled": True}], [{"enabled": False}]]}


def teil_a(ns, faelle):
    print("A) Fenster und Webseite sagen dasselbe", flush=True)
    js = ns["MS_JS"]; a = js.index("  const ON = v =>"); b = js.index("  window.MS_ST = ST;"); a2 = js.index("  const SK2 = {"); b2 = js.index("  const FACH = PAGE")
    rnd = random.Random(20261230)
    F = [[{k: rnd.choice(v) for k, v in W.items()} for W in (C_WERTE, S_WERTE, J_WERTE)] for _ in range(faelle)]
    keys = sorted(set(ns["MS_TK_KEY"].values()))
    prog = ("const fs = require('fs'), window = {}, localStorage = {getItem: () => null}, tr = k => k, tt = k => k;\n" + js[a:b] + js[a2:b2]
            + "\nconst E = JSON.parse(fs.readFileSync(0, 'utf8'));\nprocess.stdout.write(JSON.stringify({SK2, MERGE, HS, hat: Object.keys(ST), z: E.F.map(f => E.keys.map(k => { const z = ST[k](f[0], f[1], f[2]); "
              "return z ? [z[0], z[1] || '', !!z[2]] : null; }))}));")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(prog)
    r = subprocess.run(["node", f.name], input=json.dumps({"F": F, "keys": keys}), capture_output=True, text=True); os.unlink(f.name)
    if r.returncode:
        ok(False, "die Tabelle der Webseite läuft nicht: " + r.stderr[-400:]); return
    W = json.loads(r.stdout); tr0 = ns["tr"]; ns["tr"] = lambda k, lang=None: k
    try:
        falsch = {}
        for f_, z in zip(F, W["z"]):
            for k, w in zip(keys, z):
                p = ns["MS_TK_Z"][k](*f_); p = [p[0], p[1], p[2]] if p else None
                if p != w:
                    falsch.setdefault(k, (w, p))
    finally:
        ns["tr"] = tr0
    ok(not falsch, "%d Themen × %d Fälle: Wort, Farbe und «aus» gleich (Web, Fenster) %s" % (len(keys), len(F), falsch or ""))
    # the same topics have a state, the same main switches, the same merged rows
    CARD, sec = ns["MF_CARD"], {}
    for pg in ("settings", "protect"):
        for _g, its in ns["MS_PAGES"][pg]:
            for it in its:
                k = it[2] or W["SK2"].get(it[0], "")
                i = it[0][1:] if it[0].startswith("@sec:") else it[0]
                s = i[4:] if i.startswith("sec:") else {"report": "Night report", "schedule": "Schedule", "grp:mover": "Mover", "grp:security": "Security", "z:cloud": "z:cloud"}.get(i) or CARD.get(i)
                if k and s and not i.startswith("th:") and s != "_Look":
                    sec[s] = (k, i)
    ok(all(ns["MS_TK_KEY"].get(s) == k for s, (k, _i) in sec.items()) and set(ns["MS_TK_KEY"]) == set(sec), "jede Zeile mit Zustand im Web hat denselben im Fenster (%d) %s"
       % (len(sec), [(s, k, ns["MS_TK_KEY"].get(s)) for s, (k, _i) in sec.items() if ns["MS_TK_KEY"].get(s) != k] + sorted(set(ns["MS_TK_KEY"]) - set(sec))))
    web = {s: [[x for x in T if x[0] != "#"] for T in W["HS"][i]] for s, (_k, i) in sec.items() if i in W["HS"]}
    tk = {s: [list(T) for T in v] for s, v in ns["MS_TK_HS"].items()}
    ok(web == tk, "dieselben Hauptschalter (%d) %s" % (len(tk), {s: (web.get(s), tk.get(s)) for s in set(web) | set(tk) if web.get(s) != tk.get(s)}))
    mw = {k[4:]: ([x[4:] for x in v["ids"]], v["ti"]) for k, v in W["MERGE"].items() if v.get("ti")}
    ok(mw == {k: (list(v[0]), v[1]) for k, v in ns["MS_TK_MERGE"].items()}, "dieselben zusammengelegten Zeilen (%s)" % sorted(mw))


# ---- B) the real window --------------------------------------------------------------------------------------------------------------
KURZ = (("Patrol", "patrol", "patrol_dwell", 9), ("Timelapse", "timelapse_on", "timelapse_interval", 7), ("MQTT / Home Assistant", "mqtt_on", None, None), ("GPS module", "gpsmod_on", None, None), ("Clap switch", "clap_on", None, None),
        ("Solar panel", "solar_on", None, None), ("Flipper Zero", "flipper_on", None, None), ("Thermal camera", "thermal_alarm", None, None), ("Extra sensors", "sens_on", None, None))


def teil_b(ns, bilder):
    from unittest.mock import MagicMock
    import tkinter as tk
    App, CFG, tr = ns["App"], ns["CFG"], ns["tr"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    ns["log_event"] = lambda *a, **k: None
    CFG["lang"] = "de"; CFG["ui_simple"] = False; CFG["news_popup"] = False
    App._update_video = App._update_state = App._news = lambda *a, **k: None
    ns["apply_theme"](); app = App(MagicMock(), web=MagicMock()); root = app.root; root.geometry("1360x900+0+0")

    def up(n=4):
        for _ in range(n):
            root.update(); root.update_idletasks(); time.sleep(0.03)

    def bis(f, s=6):
        t = time.time() + s
        while time.time() < t and not f():
            up(1)
        return f()

    def alle(w):
        return [w] + [y for c in w.winfo_children() for y in alle(c)]
    sicht = lambda: [w for w in alle(app.side_canvas) if w.winfo_ismapped()]
    schalter = lambda: [w.lbl.cget("text") for w in sicht() if type(w).__name__ == "Toggle"]
    satz = lambda: sum(w.winfo_class() == "Label" and w.cget("text") == tr("Switch it on to see all settings – your values stay saved.") for w in sicht())
    aus = lambda sec: bool((ns["ms_tk_reihe"](ns["_ms_teile"](app, sec)) or (0, 0, 0))[2])
    zeilen = lambda: [r[0] for r in app._ms_rows]

    def tipp(w):
        w.event_generate("<ButtonPress-1>", x=2, y=2)
        try:
            w.event_generate("<ButtonRelease-1>", x=2, y=2)
        except tk.TclError:
            pass                                              # (the tap has already built the rows again)
        up(3)

    def bild(n):
        if bilder:
            os.makedirs(bilder, exist_ok=True); up(3); subprocess.run(["import", "-window", "root", os.path.join(bilder, n + ".png")], check=False)
    for stil in ("classic", "apple", "kacheln"):
        print("B) Fenster, Stil «%s»" % stil, flush=True)
        CFG["web_ui"] = dict(CFG.get("web_ui") or {}, **{"mw-stil": stil}); ns["apply_theme"](); app._rebuild(); up()
        for tab in ("settings", "protect"):
            app._tab("live"); up(2); app._tab(tab); up(); soll = [s for g in app._ms_groups for s in g[2]]; wo = "%s, %s: " % (stil, tab); zu = zeilen(); F = [(g, list(a)) for g, a, _s in app._ms_faecher]
            im = [s for _g, a in F for s in a]
            ok(len(F) >= (3 if tab == "settings" else 2) and im == [s for s in soll if aus(s)] and zu == [s for s in soll if not aus(s)], wo + "genau, was aus ist, liegt im Fach (%d Fächer, %d Zeilen); zu = nur die anderen sichtbar" % (len(F), len(im)))
            ok(all(st.cget("text") == str(len(a)) for _g, a, st in app._ms_faecher), wo + "die Anzahl stimmt")
            bild("%s_%s_zu" % (stil, tab))
            for i in range(len(F)):
                tipp(app._ms_faecher[i][2])
            ok(sorted(zeilen()) == sorted(soll) and all(dict((g[0], zeilen()[zeilen().index(a[0]):][:len(a)]) for g in app._ms_groups for g_, a in F if g_ == g[0])[g_] == a for g_, a in F), wo + "Antippen zeigt alles, nichts fehlt (%d Zeilen)" % len(soll))
            gelb = [s for s, st in app._ms_rows if st._punkt.cget("fg") == (ns["C"].get("ka_yel") if stil == "kacheln" else ns["C"]["yel"])]; ok(not set(gelb) & set(im), wo + "keine gelbe Zeile im Fach (%s)" % gelb[:4])
            bild("%s_%s_auf" % (stil, tab)); tipp(app._ms_faecher[0][2]); ok(len(zeilen()) == len(soll) - len(F[0][1]), wo + "nochmals antippen schliesst")
        app._tab("settings"); up()
        for sec, haupt, wert, neu in KURZ if stil == "classic" else KURZ[:2]:
            CFG[haupt] = False
            if wert:
                CFG[wert] = neu
            app._ms_go(None); up(); app._ms_go(sec); up(); k = schalter(); n = 2 if sec == "Thermal camera" else 1
            ok(len(k) == n and satz() == 1 and app._ms_offen[0][1].cget("text") == tr("off"), "%s: aus = kurz, nur %s" % (sec, k)); bild("%s_%s_kurz" % (stil, sec.split()[0])) if sec == "Patrol" else None
            t = next(w for w in sicht() if type(w).__name__ == "Toggle"); tipp(t.cv); ok(CFG[haupt] is True and bis(lambda: not satz()) and len(sicht()) > 12 and (not wert or CFG[wert] == neu), "%s: einschalten klappt den Rest auf%s" % (sec, ", der Wert ist noch da" if wert else ""))
            app._set(haupt, False); ok(bis(lambda: satz() == 1) and len(schalter()) == n, "%s: ausschalten macht es wieder kurz" % sec)
        if stil == "classic":                                  # every topic with a main switch gets short, none keeps its long page by mistake
            lang_ = []
            for tab in ("settings", "protect"):
                app._tab(tab); up(2)
                for sec in [x for g in app._ms_groups for y in g[2] for x in ns["_ms_teile"](app, y) if x in ns["MS_TK_HS"]]:
                    alt = {}
                    for k in ns["MS_TK_HS"][sec][0]:
                        alt[k] = CFG.get(k); CFG[k] = False if isinstance(alt[k], bool) else 0 if isinstance(alt[k], (int, float)) else "" if k == "audio_in" else "off"
                    app._ms_go(sec); up(2); auch = [o[0] for o in app._ms_offen]
                    if not satz() or not all(o[2] for o in app._ms_offen if o[0] == sec):
                        lang_.append((sec, auch))
                    CFG.update(alt); app._ms_go(None); up(1)
            ok(not lang_, "jedes Thema mit Hauptschalter wird kurz, wenn es aus ist (%d) %s" % (len(ns["MS_TK_HS"]), lang_))
        app._tab("protect"); up(); app._tab("settings"); up()                  # a new visit: Patrol is off, in the drawer
        ok("Patrol" not in zeilen(), "nichts springt: Patrouille ist aus und liegt im Fach"); app._ms_go("Patrol"); up(); app._set("patrol", True); up(12); app._ms_go(None); up()
        ok("Patrol" in next(a for g, a, _s in app._ms_faecher if g == "camhead") and next(st for g, _a, st in app._ms_faecher if g == "camhead").cget("text") == "0" and "Patrol" in zeilen(),
           "nichts springt: eingeschaltet bleibt sie am Ort (Fach offen, Anzahl 0)")
        app._tab("protect"); up(); app._tab("settings"); up(); ok("Patrol" in zeilen() and not any("Patrol" in a for _g, a, _s in app._ms_faecher), "nach dem nächsten Öffnen steht sie oben"); app._set("patrol", False)
        app._tab("protect"); up(); app._tab("settings"); up(); alles = [s for g in app._ms_groups for s in g[2]]
        ok("Rain" in alles and "Status LED" in alles and not {"Wind", "Low light", "Charge LED"} & set(alles) and ns["ms_tk_title"]("Rain") == "Regen, Wind, Nacht", "Regen/Wind/Schwachlicht und Status-/Lade-LED je eine Zeile")
        app._ms_next = "Wind"; app._tab("settings") if app.tab != "settings" else (setattr(app, "_ms_cur", "Wind"), app._rebuild()); up(8)
        ok(app._ms_cur == "Rain" and [o[0] for o in app._ms_offen] == ["Rain", "Wind", "Low light"], "ein Sprung zu «Wind» öffnet die gemeinsame Zeile (%s)" % [o[0] for o in app._ms_offen]); app._ms_next = None; app._ms_go(None); up()
        app.search_var.set(tr("Patrol")); up(); ok("Patrol" in zeilen() and not app._ms_faecher, "die Suche zeigt auch, was im Fach liegt")
        app._ms_go("Patrol"); up(); ok(satz() == 0 and len(schalter()) >= 2, "aus der Suche geöffnet: alles sichtbar, auch wenn es aus ist"); app._ms_go(None); up()
    root.destroy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--faelle", type=int, default=4000); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args(); datei = os.path.abspath(a.datei or neueste())
    tkda = not subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode and bool(os.environ.get("DISPLAY") or shutil.which("Xvfb"))
    if a.innen or not tkda:
        ns = laden(datei)
        teil_a(ns, a.faelle)
        if a.innen:
            teil_b(ns, os.path.abspath(a.bilder) if a.bilder else "")
        print("Menüs im Pi-Fenster: " + ("in Ordnung" if not FEHLER else "%d FEHLER" % len(FEHLER)), flush=True)
        if not tkda:
            import ausgelassen
            ausgelassen.melden("Teil B, das echte Fenster", "tkinter oder Xvfb fehlt")
        sys.stdout.flush(); os._exit(1 if FEHLER else 0)
    env, xv = dict(os.environ), None
    if not env.get("DISPLAY"):
        n = 60 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1360x900x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        return subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", a.bilder, "--faelle", str(a.faelle)], env=env, timeout=900).returncode
    finally:
        if xv:
            xv.terminate()


if __name__ == "__main__":
    sys.exit(main())
