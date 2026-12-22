#!/usr/bin/env python3
"""Erkennungstest – Prüfung der Pläne ohne Simulator (läuft in werkzeuge/test_runner/dauer_test.sh, Job «HP-Update»):
  1. «test3ruhig» enthält genau die Fälle von «test3» (gleiche Schlüssel, gleiche Reihenfolge) – einziger Unterschied «ruhe».
  2. Ablauf mit nachgestelltem Simulator / MoveEye: bei test3 folgt der Besuch direkt auf den Wind-Leerlauf (Wind-Regel an),
     bei test3ruhig erst, wenn MoveEye die Wind-Regel wieder aus meldet; bleibt sie an, geht es nach der Frist weiter.
  3. Zusammenfassung fürs Job-Protokoll (bericht.protokoll): Zahlen stimmen, Zeilen «SUMME|… -> …».
  python3 werkzeuge/erkennungstest/plan_pruefen.py        # Exit 0 = gut"""
import os
import sys
import tempfile
import urllib.error

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import erkennungstest as E   # noqa: E402
import faelle as F           # noqa: E402
import bericht as B          # noqa: E402
import fortschritt as FS     # noqa: E402

FEHLER = []


def pruefe(ok, text):
    print("  %s: %s" % ("ok" if ok else "FEHLER", text))
    if not ok:
        FEHLER.append(text)


class Welt:
    """nachgestellte Zeit, Simulator (/control) und MoveEye (/api/state): die Wind-Regel wie in Teil 411 (Böen der letzten
    120 s, Messung alle 3 s)"""

    def __init__(self, regel_haengt=False):
        self.t, self.wind, self.proben, self.t_probe = 1000.0, 12.0, [], 1000.0
        self.regel_haengt = regel_haengt
        self.ablauf = []                         # (Schlüssel, Wind-Regel beim Start des Besuchs an?)

    def zeit(self):
        return self.t

    def schlaf(self, s):
        ziel = self.t + max(0.0, float(s))
        while self.t_probe + 3.0 <= ziel:
            self.t_probe += 3.0
            self.proben.append((self.t_probe, self.wind))
        self.t = ziel

    def regel(self):
        if self.regel_haengt:
            return True
        return sum(1 for t, v in self.proben if self.t - t <= 120.0 and v >= 39.0) >= 2

    def ctl(self, **d):
        if d.get("action") == "set" and d.get("id") == "wind":
            self.wind = float(d["value"])
        return {"ok": True, "status": "verbunden", "info": {"pan": {"head": 0.0}}}

    def state(self):
        self.schlaf(0.1)
        return {"fps": 5.0, "present": [], "persons": 0, "strict": {"n": 2 if self.regel() else 1, "why": "wind" if self.regel() else ""}}


def ablauf(plan, regel_haengt=False):
    """den Teil «alte Orte» des Plans mit der nachgestellten Welt rechnen -> (Welt, results)"""
    w = Welt(regel_haengt)
    aus = tempfile.mkdtemp(prefix="erkplan_")
    alt = (F.time.time, F.time.sleep, F.ctl, F.mw_state, F.mw_messages, F.frame, F.load, F.log)
    F.time.time, F.time.sleep = w.zeit, w.schlaf
    F.ctl, F.mw_state, F.mw_messages = w.ctl, w.state, lambda: {"items": []}
    F.frame, F.load, F.log = (lambda name: False), (lambda: 0.0), (lambda *a: None)
    F.ST.update(ani_i=0, cur_key="", fall="", wind_t=0.0, ruhe_aus="")
    F.konfig(out=aus, shots=os.path.join(aus, "bilder"), variant=plan, fpsmin=0, ruhemax=240.0)
    echt = F.observe

    def observe(secs, tag, want, t_spawn, base, stop=None):
        w.ablauf.append((F.ST["fall"], w.regel()))
        return echt(secs, tag, want, t_spawn, base, stop)
    F.observe = observe
    try:
        art, spec, o = E.PLAENE[plan][1][0]
        F.orte("camping:tag+daemmerung", F.done_keys(), rep=2, leerwind=o.get("leerwind", 55), ruhe=o.get("ruhe", False))
    finally:
        F.observe = echt
        F.time.time, F.time.sleep, F.ctl, F.mw_state, F.mw_messages, F.frame, F.load, F.log = alt
    return w, B.lesen(os.path.join(aus, "results.jsonl"))


def schluessel(plan, laeufe=1):
    """alle Fälle eines Plans in der Reihenfolge, in der faelle.orte sie rechnet (ohne Schlafzimmer / Sonderfälle)"""
    out = []
    for schritt in E.PLAENE[plan][1]:
        if schritt[0] != "orte":
            out.append(("extra", schritt[1]))
            continue
        for spec in schritt[1].split(","):
            place, only = (spec.split(":", 1) + [""])[:2]
            if place == "schlafzimmer":
                out.append(("zimmer", ""))
                continue
            for c in (only.split("+") if only else F.PLAN[place][1]):
                for e in F.EVENTS:
                    for r in range(laeufe if e in F.PERSON_EVENTS else 1):
                        out.append(("%s|%s|%s" % (place, c, e) + ("" if r == 0 else "#%d" % (r + 1)), schritt[2].get("leerwind", 55)))
    return out


def main():
    print("--- Erkennungstest: Plan test3ruhig")
    a, b = E.PLAENE["test3"][1], E.PLAENE["test3ruhig"][1]
    pruefe(schluessel("test3", 3) == schluessel("test3ruhig", 3) and len(schluessel("test3")) > 100,
           "test3ruhig: dieselben Fälle wie test3, gleiche Reihenfolge, gleicher Wind im Leerlauf (%d Einträge)" % len(schluessel("test3")))
    ohne = [(s[0], s[1], {k: v for k, v in s[2].items() if k != "ruhe"}) if s[0] == "orte" else s for s in b]
    pruefe(ohne == a and any(s[0] == "orte" and s[2].get("ruhe") for s in b) and not any(s[0] == "orte" and "ruhe" in s[2] for s in a),
           "einziger Unterschied der Pläne: «ruhe» (test3 selbst ohne)")
    pruefe(FS.faelle_zaehlen(["test3"], lambda p: E.PLAENE[p][1], 3) == FS.faelle_zaehlen(["test3ruhig"], lambda p: E.PLAENE[p][1], 3),
           "gleiche Zahl Fälle fürs Testbild")
    yml = open(os.path.join(HIER, "..", "..", ".github", "workflows", "erkennung_hp.yml"), encoding="utf-8").read()
    wahl = yml.split("options: [", 1)[1].split("]", 1)[0].replace(" ", "").split(",")
    fall = yml.split('case "$PLAN" in ', 1)[1].split(")", 1)[0].split("|")
    pruefe(sorted(wahl) == sorted(E.PLAENE) == sorted(fall), "Workflow «Erkennung (HP)»: Auswahl und Prüfung nennen genau die Pläne")

    paar = [x for s in E.PLAENE["kivergleich"][1] for x in F.paar_liste(s[1], s[2]["runde"])]
    pp = [x for x in paar if x[2] in F.PERSON_EVENTS]
    pruefe(len(paar) == 120 and len({x[:4] for x in paar}) == 120 and len(pp) == 72 and all(
        sum(1 for x in paar if x[2] == e and x[4][0] == "alt") * 2 == sum(1 for x in paar if x[2] == e) for e in F.EVENTS),
           "kivergleich: 120 verschiedene Paare (72 mit Person), je Ereignis beginnt jedes Modell gleich oft")
    pruefe(FS.faelle_zaehlen(["kivergleich"], lambda p: E.PLAENE[p][1], 1) == 240, "kivergleich: 240 Fälle fürs Testbild")
    pruefe(16.5 < F.abend_stunde(1798000000) < 17.2 and 21.2 < F.abend_stunde(1782000000) < 22.2,
           "echte Dämmerung: Ende Dezember %.2f Uhr, Ende Juni %.2f Uhr" % (F.abend_stunde(1798000000), F.abend_stunde(1782000000)))

    def kir(k, ki, ev, det=False, fp=False):
        return {"key": k + "@" + ki, "ki": ki, "ki_ok": True, "place": "a", "cond": "tag", "event": ev, "detected": det, "false_person": fp, "fps": 5.0,
                "secs": 18, "extra": {"ai_ms": 50}}
    kr = [kir("a|tag|gehen", "alt", "gehen"), kir("a|tag|gehen", "neu", "gehen", True), kir("a|tag|kind", "alt", "kind", True),
          kir("a|tag|kind", "neu", "kind", True), kir("a|tag|tier", "alt", "tier", True, True), kir("a|tag|tier", "neu", "tier", True),
          kir("a|tag|gehen#2", "neu", "gehen", True)]
    kz = B.protokoll(kr, {})
    soll = ["SUMME|alt|personen -> 1/2 (50 %)", "SUMME|neu|personen -> 2/2 (100 %)", "SUMME|alt|tier_als_person -> 1/1 (100 %)",
            "SUMME|neu|tier_als_person -> 0/1 (0 %)", "SUMME|paare|personen_erkannt -> paare 2 beide 1 nur_alt 0 nur_neu 1 keines 0 zufall_p 1.000",
            "SUMME|paare|falsches_modell -> 0 "]
    pruefe(all(x in kz for x in soll) and abs(B.vorzeichentest(2, 10) - 0.0386) < 0.001 and "nur_neu 1" in B.markdown(kr, {}),
           "kivergleich: Zusammenfassung je Modell und Paare, halbe Paare zählen nicht (fehlt: %s)" % [x for x in soll if x not in kz])

    # Absturz mitten im Paar: Neustart, das ganze Paar noch einmal; Programm läuft, antwortet aber nicht -> beenden und neu starten
    aus = tempfile.mkdtemp(prefix="erkpaar_")
    alt_ = (F._run_case, F.goto_place, F.set_cond, F.wait_ok, F.time.sleep, F.log)
    F.goto_place = F.set_cond = lambda *x: None
    F.wait_ok, F.time.sleep, F.log = (lambda: 0), (lambda s: None), (lambda *x: None)
    F.konfig(out=aus, shots=aus)
    welt = {"n": 0, "weg": False, "neu": [], "folge": []}

    def fall(place, ck, ev, done, sfx, wind, ruhe, ki):
        k = "%s|%s|%s%s@%s" % (place, ck, ev, sfx, ki)
        if k in done:
            return
        F.ST["fall"] = k
        welt["n"] += 1
        if welt["n"] == 4:                                  # zweite Hälfte des zweiten Paars
            welt["weg"] = True
            raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
        welt["folge"].append(k)
        F.save({"key": k, "ki": ki, "event": ev, "place": place, "cond": ck})
    F._run_case = fall

    def neu(t, n):
        welt["weg"] = False
        welt["neu"].append(t)
        return ""
    try:
        rc, grund, fe = E.plan_rechnen(E.PLAENE["kiprobe"][1], lambda s: F.paare(s[1], F.done_keys(), **s[2]), lambda: [], neu, lambda *x: None,
                                       nachsehen_s=0, stumm=lambda: [("Simulator", "antwortet nicht")] if welt["weg"] else [], stumm_s=0)
    finally:
        F._run_case, F.goto_place, F.set_cond, F.wait_ok, F.time.sleep, F.log = alt_
    R_ = B.lesen(os.path.join(aus, "results.jsonl"))
    f_ = welt["folge"]
    pruefe(rc == 0 and not fe and len(R_) == 20 and len({r["key"] for r in R_}) == 20 and len(B.ki_paare(R_)) == 10,
           "Absturz im Paar: Neustart, am Schluss alle 10 Paare vollständig")
    pruefe(welt["neu"] == [[("Simulator", "antwortet nicht")]] and f_[2] == f_[3] and len(f_) == 21 and len(B.lesen(os.path.join(aus, "verworfen.jsonl"))) == 1,
           "Absturz im Paar: das angefangene Paar wird ganz wiederholt, die halbe Messung verworfen")
    pruefe(E.verbindungsfehler(ConnectionResetError()) and E.verbindungsfehler(TimeoutError()) and not E.verbindungsfehler(RuntimeError("x"))
           and not E.verbindungsfehler(urllib.error.HTTPError("x", 400, "x", {}, None)), "nur Verbindungsfehler lösen die Nachfrage aus")
    zz = B.protokoll(kr, {"paare_soll": 10, "abstuerze": [{"t": "15:48:22", "was": ["Simulator x"], "programme": ["Simulator"], "fall": "a", "ki": "alt"}]})
    pruefe("SUMME|abstuerze -> 1 (Simulator 1 MoveEye 0; Modell alt 1 neu 0)" in zz and "SUMME|paare|vollstaendig -> 3/10" in zz,
           "Abstürze und Zahl der vollständigen Paare in der Zusammenfassung")

    w3, r3 = ablauf("test3")
    wr, rr = ablauf("test3ruhig")
    pers = lambda w: [x for k, x in w.ablauf if k.split("|")[2].split("#")[0] in F.PERSON_EVENTS]      # noqa: E731
    pruefe([k for k, _ in w3.ablauf] == [k for k, _ in wr.ablauf] and len(w3.ablauf) == 18, "Ablauf: gleiche Fälle in gleicher Reihenfolge")
    pruefe(sum(pers(w3)) >= 6, "test3: Wind-Regel an bei %d von %d Personen-Besuchen (das ist der Nachlauf des Sturms)" % (sum(pers(w3)), len(pers(w3))))
    pruefe(not any(x for k, x in wr.ablauf if "|leer" not in k), "test3ruhig: Wind-Regel bei keinem Besuch an")
    warten = [r.get("ruhe_s", 0) for r in rr if r["event"] != "leer"]
    pruefe(all("ruhe_s" in r and r["wind_ruhig"] for r in rr if r["event"] != "leer") and not any("ruhe_s" in r for r in r3 + [
        r for r in rr if r["event"] == "leer"]) and all(100 <= x <= 130 for x in sorted(warten)[-2:]) and sorted(warten)[-3] < 5,
           "test3ruhig wartet nur nach dem Wind-Leerlauf (zweimal, %s s), test3 gar nicht" % " und ".join(map(str, sorted(warten)[-2:])))
    pruefe(all(r["info"].startswith("nichts, Wind 55") for r in rr if r["event"] == "leer") and sum(1 for r in rr if r["event"] == "leer") == 2,
           "Wind-Leerlauf bleibt als eigener Fall (55 km/h)")
    wh, rh = ablauf("test3ruhig", regel_haengt=True)
    hw = [r["ruhe_s"] for r in rh if r["event"] != "leer"]
    pruefe(len(rh) == 18 and all(240 <= x <= 245 for x in sorted(hw)[-2:]) and sorted(hw)[-3] == 0 and not any(r["wind_ruhig"] for r in rh if r["event"] != "leer"),
           "Wind-Regel geht nie aus (Wind im Bild): einmal pro Bedingung 240 s warten, dann weiter, «wind_ruhig» falsch im Ergebnis")

    R = [{"key": "a|tag|gehen", "place": "a", "cond": "tag", "event": "gehen", "detected": True, "t_detect": 3.0, "fps": 5.0, "secs": 18},
         {"key": "a|tag|gehen#2", "place": "a", "cond": "tag", "event": "gehen", "detected": False, "as": "nur Bewegung", "fps": 4.0,
          "secs": 18, "extra": {"strict_wind": True}},
         {"key": "a|nacht|kind", "place": "a", "cond": "nacht", "event": "kind", "detected": False, "as": "–", "fps": 4.0, "secs": 18},
         {"key": "b|nacht|kriechen", "place": "b", "cond": "nacht", "event": "kriechen", "detected": False, "as": "animal, truck", "fps": 4.0,
          "secs": 22, "ruhe_s": 110, "wind_ruhig": True},
         {"key": "a|tag|tier", "place": "a", "cond": "tag", "event": "tier", "detected": True, "false_person": True, "fps": 5.0, "secs": 18,
          "pushes": [["person", 4.0, "x"]]},
         {"key": "a|tag|fahrzeug", "place": "a", "cond": "tag", "event": "fahrzeug", "detected": True, "false_person": False, "fps": 5.0, "secs": 14},
         {"key": "a|tag|leer", "place": "a", "cond": "tag", "event": "leer", "false_person_eps": 2, "false_pushes": 1, "fps": 5.0, "secs": 45,
          "pushes": [["person", 9.0, "x"]]}]
    z = B.protokoll(R, {"plan": "test3ruhig", "moveeye": "5.19.1", "laeufe": 2})
    soll = ["SUMME|personen -> 1/4 (25 %)", "SUMME|fall|gehen -> 1/2 (50 %)", "SUMME|fall|kind -> 0/1 (0 %)", "SUMME|fall|kriechen -> 0/1 (0 %)",
            "SUMME|bedingung|nacht -> 0/2 (0 %)", "SUMME|bedingung|tag -> 1/2 (50 %)", "SUMME|ort|a -> 1/3 (33 %)", "SUMME|ort|b -> 0/1 (0 %)",
            "SUMME|tier_als_person -> 1/1 (100 %)", "SUMME|fahrzeug_als_person -> 0/1 (0 %)", "SUMME|leerlauf -> faelle 1 personen 2 pushes 1",
            "SUMME|verpasst -> 3: nur_bewegung 1 nichts 1 tier_fahrzeug 1 waerme 0",
            "SUMME|wind_regel -> personen_faelle_mit_wind_regel 1/4 (25 %)", "SUMME|wind_ruhe -> faelle 1 gewartet_s 110 laengste_s 110 nicht_ruhig 0",
            "SUMME|bilder_pro_s -> mittel 4.6 kleinster 4.0"]
    fehlt = [x for x in soll if x not in z]
    pruefe(not fehlt and all(" -> " in x for x in z if x.startswith("SUMME|")) and z[2].startswith("SUMME|lauf -> Plan test3ruhig · MoveEye 5.19.1"),
           "Zusammenfassung fürs Job-Protokoll: Personen, je Fall / Bedingung / Ort, Tier / Fahrzeug, Leerlauf, Verpasste nach Art, Bilder/s"
           + (" – fehlt: %s" % fehlt if fehlt else ""))
    pruefe(B.protokoll([], {})[2].startswith("SUMME|lauf -> ") and "SUMME|personen -> 0/0" in B.protokoll([], {}), "ohne Fälle: kein Absturz")
    print("Plan-Prüfung: %s" % ("OK" if not FEHLER else "%d Fehler" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
