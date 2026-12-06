#!/usr/bin/env python3
"""Test «Licht höchstens N Min. am Stück, dann Abkühlpause» (MoveEye Teil 639zzzzzzzzl) – mit erfundener Uhr und erfundenem PCA9685.

  Geprüft wird an der gebauten Datei (in einem eigenen Temp-Datenordner, nie mit echter Hardware):
    1. Selbsttest des Teils (Grenze, Pause, Alarm-Licht, Blinken, eigener Zähler pro Licht, Schalter aus, 5 Sprachen).
    2. Der ganze Weg: Licht «an» (wie Web / Fenster / Blinki / QR über light_set) -> lights_tick (alle Hüllen) -> Hardware._lights
       -> PCA9685 Kanal 2: nach 5 Min. aus, Protokoll «cools down – possible again at», STATE lights.cool, in der Pause bleibt
       Kanal 2 aus, nach der Pause wieder an. Infrarot auf Kanal 3 hat einen eigenen Zähler; das breite IR (163) folgt.
    3. Abschrecken (Blinken über strobe_until) zählt als Alarm: in der Pause kurz an.
    3b. «Nachts bei Bewegung» (Infrarot, neuer Standard): Wärmebild -> an, 60 s Nachlauf, eigener Lichtwechsel zählt nicht,
       am Tag aus; Umstellung alter Einstellungen «ganze Nacht» (einmal, Protokoll).
    4. Fenster-Zeile und Web: Hinweis-Text, JavaScript der Hauptseite mit node (Hülle um renderLights setzt den Text).
    5. Einstellungen: Regler / Schalter im Abschnitt «Lights», nur Administrator (USER_SETTINGS_DENY), Texte fr / it / rm.

  python3 werkzeuge/licht_pause_test.py [--datei webcam_bewegung_X_Y_Z.py]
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

LAUF = r'''
import json, os, sys, time
ns = {"__name__": "mw_licht_pause_test", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
R = {}
LOG = []
_log0 = ns["log_event"]
def _log(kind, text, *a, **k):
    LOG.append(str(text))
    return _log0(kind, text, *a, **k)
ns["log_event"] = _log
C, LP, LIGHTS, STATE = ns["CFG"], ns["LP"], ns["LIGHTS"], ns["STATE"]
try:
    R["self"] = ns["lp_selftest"]()
except Exception as e:
    import traceback; R["self"] = "FEHLER %s: %s\n%s" % (type(e).__name__, e, traceback.format_exc()[-800:])

clk = [time.time()]
LP["now"] = lambda: clk[0]
LP.update(raw=None, white={}, ir={}, strobe_seen=float(LIGHTS.get("strobe_until", 0.0) or 0.0), strobe_t=0.0)
LIGHTS["alarm_t"] = 0.0
C.update(sim_on=False, light_white_out="pca:2", light_ir_out="pca:3", light_white_pct=100, light_ir_pct=100, light_ir_wide=True,
         light_white="off", light_ir="off", light_cool_on=True, light_max_min=5, light_pause_min=5, light_alarm_s=30)
ns["save_settings"] = lambda *a, **k: None
ns["PAUSING"]["on"] = False
sw = []
class FakePCA:
    def dim(self, ch, pct): sw.append((ch, pct > 0))
    def switch(self, ch, on): sw.append((ch, bool(on)))
hw = ns["Hardware"].__new__(ns["Hardware"]); hw.pca = FakePCA(); hw._pca_lights = {}
def ch(c):
    v = [x[1] for x in sw if x[0] == c]
    return v[-1] if v else None
def tick(sec, step=1.0):
    for _ in range(int(sec / step)):
        clk[0] += step; hw._lights({})
ok, err = ns["light_set"]("white", "on")
R["set"] = [ok, err]
tick(10); R["w10"] = ch(2)
tick(285); R["w295"] = ch(2)
n0 = len(LOG)
tick(10); R["w305"] = ch(2); R["log_off"] = [x for x in LOG[n0:] if "cools down" in x]
R["cool"] = (STATE.get("lights") or {}).get("cool")
R["state_white"] = (STATE.get("lights") or {}).get("white")
R["lines"] = ns["lp_lines"]("de")
tick(120); R["w_pause"] = ch(2)
R["no_spam"] = sum(1 for x in LOG[n0:] if "White light ON" in x)
# alarm during the pause: on for 30 s
LIGHTS["alarm_t"] = clk[0]
tick(5); R["w_alarm"] = ch(2)
tick(40); R["w_after_alarm"] = ch(2)
LIGHTS["alarm_t"] = 0.0
# after the pause: on again
tick(ns["lp_until"]("white") - clk[0] + 3); R["w_again"] = ch(2)
# infrared: own counter, the wide infrared light (channel 4) follows
ns["light_set"]("ir", "on")
tick(10); R["ir10"] = [ch(3), ch(ns["WEIT_IR_CH"])]
tick(300); R["ir310"] = [ch(3), ch(ns["WEIT_IR_CH"]), bool(ns["lp_until"]("ir"))]
# deterrence (strobe) during the pause of the infrared light counts as an alarm for the white light too - here: white in its pause
ns["light_set"]("ir", "off"); tick(2)
LP["white"] = {}; tick(301)                              # white: again 5 min -> pause
R["w_pause2"] = [ch(2), bool(ns["lp_until"]("white"))]
LIGHTS["strobe_until"] = clk[0] + 8
seen = []
for _ in range(6):
    clk[0] += 0.5; time.sleep(0.25); hw._lights({}); seen.append(ch(2))
R["strobe"] = seen
LIGHTS["strobe_until"] = 0.0
# switched off: no limit
C["light_cool_on"] = False; tick(2); R["off_w"] = ch(2)
C["light_cool_on"] = True
# «at night when something moves» (infrared), the real chain with channel 3
dark = [True]; ns["is_dark"] = lambda: dark[0]
C.update(light_white="off", light_ir="auto", light_ir_auto="motion_dark", light_motion_s=60)
LP.update(ir={}, white={}, mot_t={}, mot_on={}, sw_t=0.0); LIGHTS["alarm_t"] = 0.0; STATE["present"] = []
tick(20); R["m_quiet"] = ch(3)
n1 = len(LOG)
STATE["present"] = ["warm"]; tick(1); R["m_warm"] = ch(3)
STATE["present"] = ["prealarm"]; tick(2); STATE["present"] = []          # the picture changes when the light goes on: not a movement
tick(57); R["m_hold"] = ch(3); tick(1); R["m_off"] = ch(3)
R["m_log"] = [x for x in LOG[n1:] if "movement" in x]
STATE["present"] = ["prealarm"]; tick(3); R["m_settle"] = ch(3)           # right after switching off: the camera does not count
STATE["present"] = []; tick(70)
dark[0] = False; STATE["present"] = ["warm"]; tick(3); R["m_day"] = ch(3); dark[0] = True; STATE["present"] = []
R["choices"] = [x[0] for x in ns["text_choice_pairs"]("light_ir_auto")]
# migration of an older settings file: «the whole night» -> «at night when something moves», once, with a log line
n2 = len(LOG)
ns["apply_settings"]({"cfg": {"light_ir": "auto", "light_ir_auto": "dark"}})
R["mig"] = [C.get("light_ir_auto"), C.get("light_ir_mig"), [x for x in LOG[n2:] if "now means" in x][:1]]
C["light_ir_auto"] = "dark"
ns["apply_settings"]({"cfg": {"light_ir": "auto", "light_ir_auto": "dark", "light_ir_mig": True}})
R["mig2"] = C.get("light_ir_auto")
R["default"] = ns["DEFAULTS"].get("light_ir_auto")
# settings and texts
R["sliders"] = [s[1] for s in ns["SLIDERS"] if s[0] == "Lights"]
R["toggles"] = [s[1] for s in ns["TOGGLES"] if s[0] == "Lights"]
R["deny"] = all(k in ns["USER_SETTINGS_DENY"] for k in ns["LP_DEF"])
R["tr"] = {L: ns["trf"]("Light cools down – possible again at {time}", L, time="21:30") for L in ("de", "fr", "it", "rm", "en")}
R["js"] = ns["LP_JS"]
R["page_has"] = 'id="lp-js"' in ns["WEB_PAGE"]
R["help"] = [ns["HELP_PAGE"].count('id="lp-help"')] + [('id="lp-help"' in ns["HELP_X"].get(L, "")) for L in ("fr", "it", "rm")]
print("RESULT " + json.dumps(R, ensure_ascii=False, default=str))
'''

NODE = r'''
const $ = s => document.q[s] || null;
const document = {q: {}};
function el() {}
let LANG = "de"; const LOCALE = () => "de-CH";
const I18N = {de: {"Light cools down – possible again at {time}": "Licht kühlt ab – wieder möglich um {time}"}};
const t = k => I18N.de[k] || k;
function mk(id) { const o = {id, textContent: "", cl: new Set(), classList: {add: c => o.cl.add(c), remove: c => o.cl.delete(c)}}; document.q["#" + id] = o; return o; }
var renderLights = function (L, st) { mk("lq-info-white").textContent = ""; mk("lq-info-ir").textContent = ""; };
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = a.datei or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                           key=lambda p: tuple(int(x) for x in re.findall(r"\d+", os.path.basename(p))))
    datei = os.path.abspath(datei)
    tmp = tempfile.mkdtemp(prefix="mw_lichtpause_")
    fehler = []
    try:
        r = subprocess.run([sys.executable, "-c", LAUF, datei], capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, MOTIONWATCH_HOME=tmp, HOME=tmp), cwd=os.path.dirname(datei))
        m = [ln for ln in r.stdout.splitlines() if ln.startswith("RESULT ")]
        if not m:
            print(r.stdout[-3000:], r.stderr[-3000:])
            print("FEHLER: kein Ergebnis")
            return 1
        R = json.loads(m[-1][7:])

        def ok(cond, txt):
            print(("  ok   " if cond else "  FEHLER ") + txt)
            if not cond:
                fehler.append(txt)
        ok(isinstance(R["self"], str) and not R["self"].startswith("FEHLER"), "Selbsttest: " + str(R["self"])[:300])
        ok(R["set"] == [True, ""], "light_set(white, on) ok")
        ok(R["w10"] is True and R["w295"] is True, "weiss an (Kanal 2) bis 4:55")
        ok(R["w305"] is False, "nach 5 Min.: Kanal 2 aus")
        ok(bool(R["log_off"]) and "possible again at" in R["log_off"][0], "Protokoll: " + (R["log_off"] or ["–"])[0])
        ok(isinstance(R["cool"], dict) and R["cool"].get("white", 0) > 0 and not R["cool"].get("ir"), "STATE lights.cool white")
        ok(R["state_white"] is False, "STATE lights.white = aus (Web / Fenster / Simulator sehen aus)")
        ok(bool(R["lines"]) and "Licht kühlt ab – wieder möglich um" in R["lines"][0], "Fenster-Zeile: " + str(R["lines"]))
        ok(R["w_pause"] is False, "in der Pause bleibt Kanal 2 aus (Licht weiter «an» gewünscht)")
        ok(R["no_spam"] == 0, "kein «White light ON» bei jedem Bild in der Pause")
        ok(R["w_alarm"] is True and R["w_after_alarm"] is False, "Alarm: trotz Pause kurz an, nach 30 s wieder aus")
        ok(R["w_again"] is True, "nach der Pause wieder an")
        ok(R["ir10"] == [True, True], "Infrarot Kanal 3 + breites IR an: %s" % R["ir10"])
        ok(R["ir310"][0] is False and R["ir310"][1] is False and R["ir310"][2], "Infrarot nach 5 Min. aus (eigener Zähler), breites IR folgt: %s" % R["ir310"])
        ok(R["w_pause2"] == [False, True], "weiss erneut in der Pause")
        ok(any(x is True for x in R["strobe"]), "Abschrecken (Blinken) zählt als Alarm: in der Pause kurz an %s" % R["strobe"])
        ok(R["off_w"] is True, "Schalter aus: keine Grenze")
        ok(R["m_quiet"] is False, "IR «nachts bei Bewegung»: ruhig = aus")
        ok(R["m_warm"] is True and R["m_hold"] is True and R["m_off"] is False, "Wärmebild -> IR an, 60 s Nachlauf, dann aus")
        ok(len(R["m_log"]) >= 2, "Protokoll: %s" % R["m_log"][:2])
        ok(R["m_settle"] is False, "Bildwechsel durch das eigene Licht zählt nicht als Bewegung")
        ok(R["m_day"] is False, "am Tag kein IR")
        ok(R["choices"][0] == "motion_dark" and "dark" in R["choices"], "Auswahl: nachts bei Bewegung (neu) + die ganze Nacht (bleibt): %s" % R["choices"])
        ok(R["mig"][0] == "motion_dark" and R["mig"][1] is True and R["mig"][2], "alte Einstellung «ganze Nacht» umgestellt + Protokoll: %s" % R["mig"])
        ok(R["mig2"] == "dark" and R["default"] == "motion_dark", "danach wieder gewählt: bleibt; Standard = nachts bei Bewegung")
        ok(R["sliders"][-3:] == ["light_max_min", "light_pause_min", "light_alarm_s"] or
           all(k in R["sliders"] for k in ("light_max_min", "light_pause_min", "light_alarm_s")), "Regler im Abschnitt Lights")
        ok("light_cool_on" in R["toggles"] and R["deny"], "Schalter im Abschnitt Lights, nur Administrator")
        tr = R["tr"]
        ok(tr["de"].startswith("Licht kühlt ab") and tr["fr"].startswith("La lumière refroidit") and tr["it"].startswith("La luce si")
           and tr["rm"].startswith("La glisch") and tr["en"].startswith("Light cools down"), "Texte 5 Sprachen")
        ok(R["page_has"] and R["help"] == [2, True, True, True], "Hauptseite mit Skript, Anleitung de / en / fr / it / rm")
        node = shutil.which("node")
        if node:
            js = R["js"].replace('<script id="lp-js">', "").replace("</script>", "")
            code = NODE + js + r'''
const u = Math.floor(Date.now() / 1000) + 300;
renderLights({}, {lights: {cool: {white: u, ir: 0}}});
const w = document.q["#lq-info-white"], i = document.q["#lq-info-ir"];
console.log(JSON.stringify([w.textContent, i.textContent, w.cl.has("lp-cool")]));
'''
            p = os.path.join(tmp, "lp.js")
            open(p, "w", encoding="utf-8").write(code)
            rn = subprocess.run([node, p], capture_output=True, text=True, timeout=60)
            try:
                out = json.loads(rn.stdout.strip().splitlines()[-1])
            except Exception:
                out = None
            ok(bool(out) and out[0].startswith("🌡 Licht kühlt ab – wieder möglich um") and out[1] == "" and out[2],
               "Web-JS (node): " + (str(out) if out else rn.stderr[-300:]))
        else:
            print("  (node fehlt: JavaScript nicht geprüft)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(fehler) if fehler else "alles ok")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
