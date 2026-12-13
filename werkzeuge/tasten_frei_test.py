#!/usr/bin/env python3
"""Test «Weitere Tasten» (MoveEye Teil 639zzzzzzzzzzt, 163a, 599c) – mit einem erfundenen gpiozero, nie mit echter Hardware.

  Geprüft wird:
    1. Erkennung kurz / lang / doppelt mit erfundener Uhr (XBtnPress), «kurz» sofort ohne Aufgabe für «doppelt».
    2. Echter Tasten-Faden mit erfundenem GPIO (Pull-up, gedrückt = 1): kurz, doppelt, lang lösen die gewählten Aufgaben aus;
       SOS erst nach 3 s (auch wenn «Lang drücken» 1.5 s ist), nie auf kurz / doppelt.
    3. Aufgaben: Radio an / aus / nächster Sender / lauter / leiser, Licht, Patrouille, 10-s-Clip, Kopf, Status ansagen, Blinki,
       SOS-Lampe (echte Funktionen von MoveEye, nur Radio / Sprache / Blinki erfunden).
    4. GPIO-Auswahl: belegte Pins nie wählbar (I2C, Wärmebild / SPI, UART, X1206, Lade-LED, Tasten, Relais, PIR 5, 1-Wire 4);
       Konflikte (z. B. Taste «Schutz» = 16 mit X1206, zwei Zusatztasten auf einem Pin) in der Selbstdiagnose.
    5. Rechte: nur der Administrator ändert die Belegung (Benutzer mit Recht «Einstellungen», App-Schlüssel, Sperre).
    6. Simulator: «buttons» mit «x1» … wie ein GPIO; Texte in 5 Sprachen; Anleitung; Selbsttest des Teils.

  python3 werkzeuge/tasten_frei_test.py [--datei webcam_bewegung_X_Y_Z.py]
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

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []

LAUF = r'''
import json, os, sys, time, types, threading
PINS = {}
OPENED = []
class FakeIn:
    def __init__(self, g, pull_up=True):
        if g in OPENED:
            raise RuntimeError("busy")
        self.g = g; OPENED.append(g)
    @property
    def value(self):
        return 1 if PINS.get(self.g) else 0
    def close(self):
        if self.g in OPENED:
            OPENED.remove(self.g)
gz = types.ModuleType("gpiozero"); gz.DigitalInputDevice = FakeIn
sys.modules["gpiozero"] = gz
ns = {"__name__": "mw_tasten_test", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
CFG = ns["CFG"]; R = {}
CALLS = []
def rec(name, ret=(True, "")):
    def f(*a, **k):
        CALLS.append(name); return ret
    return f
ns["save_settings"] = lambda *a, **k: None
ns["UPS_X12"].update(probed=True, seen=False)
CFG.update(sim_on=False, ups_model="auto", btn_on=False, btn_long_s=1.5, btn_debounce_ms=50, xbtn_double_ms=350)

# 1. detection with a fake clock
P = ns["XBtnPress"]
def run(p, seq):
    out = []
    for lvl, t in seq:
        out += p.feed(lvl, t)
    return out
p = P("t", 0.05, 1.5, 0.35, True)
R["d_short"] = run(p, [(True, 0.0), (True, 0.1), (False, 0.2), (False, 0.3), (False, 0.5), (False, 0.8)])
R["d_double"] = run(p, [(True, 1.0), (True, 1.1), (False, 1.15), (False, 1.25), (True, 1.35), (True, 1.45), (False, 1.5), (False, 1.6), (False, 2.2)])
R["d_long"] = run(p, [(True, 3.0), (True, 3.1), (True, 4.0), (True, 4.6), (False, 4.7), (False, 4.8), (False, 5.5)])
R["d_slow2"] = run(p, [(True, 6.0), (True, 6.1), (False, 6.2), (False, 6.3), (False, 6.8), (True, 7.0), (True, 7.1), (False, 7.2), (False, 7.3), (False, 7.9)])
p.want_double = False
R["d_nodbl"] = run(p, [(True, 8.0), (True, 8.1), (False, 8.2), (False, 8.26)])
R["d_bounce"] = run(P("b", 0.05, 1.5, 0.35, True), [(True, 0.0), (False, 0.01), (True, 0.02), (False, 0.03), (False, 0.5)])

# 2. the real thread with the fake GPIO
EV = []
ns["xbtn_do"] = lambda act, src="GPIO": (EV.append((act, src)), (True, act))[1]
CFG.update(xbtn1_on=True, xbtn1_gpio="25", xbtn1_short="radio", xbtn1_double="light", xbtn1_long="status",
           xbtn2_on=True, xbtn2_gpio="20", xbtn2_short="sos", xbtn2_double="sos", xbtn2_long="sos")
ns["xbtn_start"]()
def press(g, s):
    PINS[g] = True; time.sleep(s); PINS[g] = False
def wait(n, t=3.0):
    t0 = time.time()
    while len(EV) < n and time.time() - t0 < t:
        time.sleep(0.02)
    time.sleep(0.1)
time.sleep(0.5)
R["opened"] = sorted(OPENED)
press(25, 0.15); wait(1); R["g_short"] = list(EV); EV.clear()
press(25, 0.1); time.sleep(0.12); press(25, 0.1); wait(1); R["g_double"] = list(EV); EV.clear()
press(25, 1.8); wait(1); R["g_long"] = list(EV); EV.clear()
press(20, 0.15); time.sleep(0.8); R["g_sos_short"] = list(EV); EV.clear()
press(20, 2.0); time.sleep(0.5); R["g_sos_2s"] = list(EV); EV.clear()
press(20, 3.3); wait(1); R["g_sos_3s"] = list(EV); EV.clear()
R["presses"] = [x for x in list(ns["LED"]["presses"]) if str(x.get("btn", "")).startswith("x")][-3:]
R["log"] = [e["text"] for e in ns["STATE"]["events"][:30] if "Button «" in e["text"]][:3]
CFG.update(xbtn1_on=False, xbtn2_on=False)
time.sleep(0.6)
R["closed"] = sorted(OPENED)
ns["xbtn_do"] = ns["_xbtn_do_orig"] if "_xbtn_do_orig" in ns else None

# 3. the jobs (the real functions of MoveEye; radio, speech and Blinki made up)
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns2 := {"__name__": "mw_tasten_test2", "__file__": ns["__file__"]})
d = ns2["xbtn_do"]; C2 = ns2["CFG"]
ns2["save_settings"] = lambda *a, **k: None
C2.update(sim_on=False, radio_stations=[{"id": "a1", "name": "SRF 1", "url": "http://x/a"}, {"id": "b2", "name": "SRF 3", "url": "http://x/b"}],
          radio_last="a1", radio_volume=50, light_white_out="pca:2", light_white="off", patrol=False)
ns2["radio_play"] = lambda sid=None, who="web", **k: (CALLS.append(("play", sid)), ns2["RADIO"].update(want=True, sid=sid or "a1"), (True, ""))[2]
ns2["radio_stop"] = lambda why="", who="", quiet=False: (CALLS.append(("stop",)), ns2["RADIO"].update(want=False))[0] or True
SAID = []
ns2["tts_say"] = lambda text, lang=None, save=False: (SAID.append(text), (True, ""))[1]
ns2["blinki_listen"] = lambda why="button", beep=True: (CALLS.append(("blinki", why)), (True, ""))[1]
ns2["STATE"]["battery"] = {"pct": 77}; ns2["STATE"]["env"] = {"t": 11.6}
ns2["log_event"]("person", "Person detected")
J = {}
for a in ("radio", "radio_next", "vol_up", "vol_down", "radio", "light", "light", "patrol", "clip", "home", "status", "talk", "sos", "sos", "photo"):
    try:
        J.setdefault(a, []).append(list(d(a, "GPIO 25")))
    except Exception as e:
        J.setdefault(a, []).append(["EXC", "%s: %s" % (type(e).__name__, e)])
R["jobs"] = J; R["calls"] = [list(c) if isinstance(c, tuple) else c for c in CALLS]; R["said"] = SAID
R["light"] = C2["light_white"]; R["vol"] = C2["radio_volume"]; R["patrol"] = C2["patrol"]
R["clip"] = ns2["QUICK"]["rec_until"] - time.time()
R["sos_on"] = ns2["ALM_SOS"]["on"]
if "gl_set" in ns2:
    R["guests"] = [list(d("guests", "GPIO 25")), bool(ns2["gl_active"]()), list(d("guests", "GPIO 25")), bool(ns2["gl_active"]())]
else:
    R["guests"] = list(d("guests", "GPIO 25"))
R["acts"] = list(ns2["XBTN_ACTS"])

# 4. GPIO choice and conflicts
C = ns2["CFG"]; tcp = ns2["text_choice_pairs"]
C.update(btn_on=True, btn_gpio_protect="12", btn_gpio_ack="26", charge_led_gpio="13", charge_led_on=True, cled_tap_gpio="",
         xbtn1_on=False, xbtn2_on=False, xbtn1_gpio="25", xbtn2_gpio="20", xbtn3_gpio="21", xbtn4_gpio="19", thermal_source="senxor")
R["free1"] = [g for g, _t in tcp("xbtn1_gpio") if g]
R["labels"] = [t for g, t in tcp("xbtn1_gpio") if g][:2]
R["short_acts"] = [a for a, _t in tcp("xbtn1_short")]
R["long_acts"] = [a for a, _t in tcp("xbtn1_long")]
R["k0"] = ns2["gpio_konflikte"]()
ns2["UPS_X12"].update(seen=True); C["btn_gpio_protect"] = "16"
R["k_x12"] = ns2["gpio_konflikte"]()
hc = ns2["health_check"]("de")
items = hc.get("items") if isinstance(hc, dict) else hc
R["hc"] = [x for x in items if isinstance(x, dict) and x.get("id") == "gpio"]
ns2["UPS_X12"].update(seen=False); C["btn_gpio_protect"] = "12"
C.update(xbtn1_on=True, xbtn2_on=True, xbtn2_gpio="25")
R["k_dup"] = ns2["gpio_konflikte"](); R["ok_dup"] = ns2["xbtn_gpio_ok"]()
C.update(xbtn2_on=False, xbtn1_gpio="5", sensors=[{"id": "abcd1234", "name": "PIR", "kind": "pir", "src": "gpio:5", "alarm": "armed"}])
R["k_pir"] = ns2["gpio_konflikte"]()
C.update(sensors=[], xbtn1_gpio="25")
R["sens_used"] = 25 in ns2["sens_used_gpios"]()
R["relay_free"] = 25 in ns2["sens_free_gpios"]()
R["btn_choice"] = [g for g, _t in tcp("btn_gpio_ack") if g]

# 5. rights
ra = ns2["role_allows"]
R["r_admin"] = ra("admin", "/api/set", "POST", {"key": "xbtn1_short", "value": "radio"})
R["r_custom"] = ra("custom", "/api/set", "POST", {"key": "xbtn1_short", "value": "radio"}, perms=["settings"])
R["r_text"] = ra("custom", "/api/text", "POST", {"key": "xbtn1_name", "value": "x"}, perms=["settings"])
R["r_other"] = ra("custom", "/api/set", "POST", {"key": "btn_long_s", "value": 2}, perms=["settings"])
R["deny"] = all(k in ns2["USER_SETTINGS_DENY"] and k in ns2["APPKEY_DENY_KEYS"] and k in ns2["LOCK_DENY_KEYS"] for k in ns2["XBTN_DEFAULTS"])

# 6. simulator, texts, manual, self-test
EV2 = []
ns2["xbtn_do"] = lambda act, src="GPIO": (EV2.append((act, src)), (True, act))[1]
ns2["XBTN"]["sync"] = True
C.update(xbtn1_on=True, xbtn1_short="photo", xbtn1_double="none", xbtn1_long="home")
ns2["xbtn_sim"]({"x1": {"down": False, "seq": 3, "last_ms": 0}}, 100.0)
ns2["xbtn_sim"]({"x1": {"down": False, "seq": 4, "last_ms": 200}}, 101.0)
ns2["xbtn_sim"]({"x1": {"down": True, "held_ms": 1700, "seq": 4}}, 103.0)
R["sim"] = [list(x) for x in EV2]
R["tr"] = {L: ns2["tr"]("Extra button 2: long", L) for L in ("de", "en", "fr", "it", "rm")}
R["tr_act"] = {L: ns2["tr"]("Talk to Blinki / Claude", L) for L in ("de", "en", "fr", "it", "rm")}
R["help"] = ['id="xbtn-help"' in ns2["HELP_PAGE"], ns2["HELP_PAGE"].count('id="xbtn-help"')] + [('id="xbtn-help"' in (ns2["HELP_X"].get(L) or "")) for L in ("fr", "it", "rm")]
R["sub"] = [ns2.get("MENU_SUB", {}).get("xbtn%d_short" % i) for i in (1, 2, 3, 4)]
R["section"] = sorted({x[0] for x in ns2["TEXTS"] if str(x[1]).startswith("xbtn")} | {x[0] for x in ns2["TOGGLES"] if str(x[1]).startswith("xbtn")})
schema = ns2["web_schema"]("de")
R["schema"] = sorted(x["key"] for s in schema for k_ in ("toggles", "sliders", "texts") for x in (s.get(k_) or []) if str(x.get("key", "")).startswith("xbtn"))
try:
    R["selftest"] = ns2["xbtn_selftest"]()
except Exception as e:
    R["selftest"] = "FEHLER %s: %s" % (type(e).__name__, e)
print("ERG " + json.dumps(R, ensure_ascii=False, default=str))
sys.stdout.flush()
os._exit(0)
'''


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
    print("Weitere Tasten · " + os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_tasten_")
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("1  Erkennung (erfundene Uhr)")
    ok(R["d_short"] == ["short"], "kurz: %s" % R["d_short"])
    ok(R["d_double"] == ["double"], "doppelt (2× kurz innert 350 ms): %s" % R["d_double"])
    ok(R["d_long"] == ["long"], "lang (1.5 s): %s" % R["d_long"])
    ok(R["d_slow2"] == ["short", "short"], "2× kurz mit Pause = 2× kurz: %s" % R["d_slow2"])
    ok(R["d_nodbl"] == ["short"], "ohne Aufgabe für «doppelt»: kurz sofort beim Loslassen: %s" % R["d_nodbl"])
    ok(R["d_bounce"] == [], "Prellen unter 50 ms zählt nicht: %s" % R["d_bounce"])
    print("2  Tasten-Faden mit erfundenem GPIO")
    ok(R["opened"] == [20, 25], "GPIO 25 und 20 mit Pull-up geöffnet: %s" % R["opened"])
    ok([x[0] for x in R["g_short"]] == ["radio"] and R["g_short"][0][1] == "GPIO 25", "kurz -> Radio: %s" % R["g_short"])
    ok([x[0] for x in R["g_double"]] == ["light"], "doppelt -> Licht: %s" % R["g_double"])
    ok([x[0] for x in R["g_long"]] == ["status"], "lang -> Status ansagen: %s" % R["g_long"])
    ok(R["g_sos_short"] == [], "SOS nie auf kurz: %s" % R["g_sos_short"])
    ok(R["g_sos_2s"] == [], "SOS nicht nach 2 s: %s" % R["g_sos_2s"])
    ok([x[0] for x in R["g_sos_3s"]] == ["sos"], "SOS nach 3 s: %s" % R["g_sos_3s"])
    ok(any(p.get("label") for p in R["presses"]) and R["log"], "jeder Druck im Protokoll und in /api/led: %s" % R["log"][:1])
    ok(R["closed"] == [], "ausgeschaltet: GPIO wieder frei (%s)" % R["closed"])
    print("3  Aufgaben")
    J = R["jobs"]
    ok(J["radio"][0][0] and J["radio"][1][0] and ["stop"] in R["calls"], "Radio an / aus: %s" % J["radio"])
    ok(J["radio_next"][0][0] and ["play", "b2"] in R["calls"], "nächster Sender: %s" % J["radio_next"])
    ok(J["vol_up"][0][0] and R["vol"] == 50, "lauter / leiser (+10 / -10): %s" % R["vol"])
    ok(J["light"][0] == [True, "white light on"] and J["light"][1] == [True, "white light off"] and R["light"] == "off", "Licht an / aus: %s" % J["light"])
    ok(J["patrol"][0][0] and R["patrol"] is True, "Patrouille an")
    ok(J["clip"][0][0] and 8 < R["clip"] <= 10.5, "10-s-Clip: %s" % R["clip"])
    ok(J["home"][0][0] is not None, "Kopf in Grundstellung: %s" % J["home"])
    ok(J["status"][0][0] and R["said"] and "77" in R["said"][0] and "12" in R["said"][0], "Status ansagen: %s %s" % (J["status"], R["said"][:1]))
    ok(J["talk"][0][0] and ["blinki", "button"] in R["calls"], "Blinki fragen")
    ok(J["sos"][0] == [True, "SOS lamp on"] and J["sos"][1] == [True, "SOS lamp off"] and R["sos_on"] is False, "SOS-Lampe an / aus: %s" % J["sos"])
    ok(J["photo"][0][0] is False, "Foto ohne Bild: sauber abgelehnt (%s)" % J["photo"])
    g = R["guests"]
    ok((isinstance(g[0], list) and g[0][0] and g[1] is True and g[2][0] and g[3] is False) or (g[0] is False), "Gäste erwartet an / aus: %s" % g)
    ok(not any(a in ("off", "disarm") for a in R["acts"]), "«Schutz aus» ist keine Aufgabe: %s" % R["acts"])
    print("4  GPIO-Auswahl und Konflikte")
    for b in ("2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "22", "23", "24", "26", "27", "20", "21", "19"):
        ok(b not in R["free1"], "GPIO %s nicht wählbar (%s)" % (b, R["free1"]))
    ok(R["free1"][:2] == ["25", "18"], "frei zuerst 25, 18: %s" % R["free1"])
    ok(R["labels"] and "Pin 22" in R["labels"][0], "mit Pin-Nummer: %s" % R["labels"])
    ok("sos" not in R["short_acts"] and "sos" in R["long_acts"], "SOS nur bei «lang» wählbar")
    ok(R["k0"] == [], "ab Werk kein Konflikt: %s" % R["k0"])
    ok([16, ["Geekworm X1206 (charging)", "Button «Protection»"]] in R["k_x12"], "Taste «Schutz» = 16 mit X1206: Konflikt (%s)" % R["k_x12"])
    ok(R["hc"] and R["hc"][0]["level"] == "warn" and "GPIO 16" in R["hc"][0]["text"] and "Taste «Schutz»" in R["hc"][0]["text"],
       "Selbstdiagnose meldet ihn: %s" % R["hc"])
    ok([25, ["Extra button 1", "Extra button 2"]] in R["k_dup"] and R["ok_dup"] == {}, "zwei Zusatztasten auf GPIO 25: Konflikt, beide bleiben aus")
    ok(any(k[0] == 5 for k in R["k_pir"]), "PIR und Taste auf GPIO 5: Konflikt (%s)" % R["k_pir"])
    ok(R["sens_used"] and not R["relay_free"], "Relais / Sensoren / Lichter sehen die eingeschaltete Zusatztaste als belegt")
    ok("25" not in R["btn_choice"], "Taste «Alarm quittieren» kann GPIO 25 der Zusatztaste nicht wählen")
    print("5  Rechte")
    ok(R["r_admin"] is True and not R["r_custom"] and not R["r_text"] and R["deny"], "nur der Administrator ändert (%s %s %s)" % (R["r_admin"], R["r_custom"], R["r_text"]))
    ok(R["r_other"] is True, "Gegenprobe: Benutzer mit «Einstellungen» darf «Lang drücken»")
    print("6  Simulator, Texte, Anleitung, Selbsttest")
    ok([x[0] for x in R["sim"]] == ["photo", "home"] and all(x[1] == "simulator" for x in R["sim"]), "Simulator «x1»: kurz, lang: %s" % R["sim"])
    t = R["tr"]
    ok(t["de"] == "Zusatztaste 2: lang" and len(set(t.values())) == 5, "Texte 5 Sprachen: %s" % t)
    ok(len(set(R["tr_act"].values())) == 5, "Aufgaben 5 Sprachen: %s" % R["tr_act"])
    ok(R["help"] == [True, 2, True, True, True], "Anleitung de / en / fr / it / rm: %s" % R["help"])
    ok(R["sub"] == ["xbtn1", "xbtn2", "xbtn3", "xbtn4"], "Unterabschnitte «Zusatztaste n ▸»: %s" % R["sub"])
    ok(R["section"] == ["Buttons"] and len(R["schema"]) == 25, "Einstellungen › Tasten (Web-Schema %d Einträge)" % len(R["schema"]))
    ok(str(R["selftest"]).startswith("short / long / double"), "Selbsttest des Teils: %s" % R["selftest"])
    print("\n" + ("Tasten-Test OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
