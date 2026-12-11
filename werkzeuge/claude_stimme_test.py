#!/usr/bin/env python3
"""Test «Roboter-/Chat-Stimme flüssiger» (Teile 639zzb_piper_stimme + 639zzzzk_claude_sprache, Auftrag 08.12.2026) – ohne echte
Stimme, ohne Lautsprecher, ohne Cloud.

Eine Ersatz-Piper (rechnet so lange wie ein Pi 5, ungefähr: FEST + PRO_ZEICHEN pro Zeichen) und ein Ersatz-Lautsprecher (spielt so
lange wie der Satz dauert) messen die Pause zwischen den Sätzen und die Zeit bis zum ersten Ton, während «Claude» die Antwort Stück
für Stück schreibt (wie der Strom der Cloud). Geprüft:
  1. Früher anfangen: ccv_units liefert den ersten fertigen Satz schon aus der Zeile, die noch geschrieben wird; ein gesprochenes
     Stück ändert sich nie (jeder Anfang des Textes), lange Sätze nach einem Komma.
  2. Vorausrechnen: während ein Satz spielt, sind die nächsten schon im Zwischenspeicher (piper_ahead); kein Satz wird doppelt
     gerechnet; Pause zwischen den Sätzen klein.
  3. Stopp: claude_voice_cut leert die Warteschlange sofort, danach kein weiterer Satz; /api/claude/hush {ahead: 1} (Handy) ebenso.
  4. Handy: /api/claude/say Stück n rechnet n+1, n+2 voraus und gibt den Text des Stücks mit («say»).
  5. Tempo ab Werk 1,15, eine eigene Wahl bleibt (piper_speed_migrate).
  --vorher DATEI: dieselbe Messung mit einer älteren MoveEye-Datei (vorher / nachher im Bericht).

  python3 werkzeuge/claude_stimme_test.py [--datei webcam_bewegung_X_Y_Z.py] [--vorher ALTE.py]
"""
import argparse
import glob
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import wave

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEST, PRO_ZEICHEN = 0.12, 0.004          # Ersatz-Piper: Rechenzeit (s) = FEST + PRO_ZEICHEN × Zeichen (Pi 5 warm, geschätzt)
TON_ZEICHEN = 0.03                       # Ersatz-Ton: Dauer (s) pro Zeichen bei Tempo 1.0 (verkürzt, damit der Test schnell ist)
START_S = 0.04                           # Ersatz-Lautsprecher: bis der Ton beginnt (aplay)
SCHREIBEN = (8, 0.03)                    # «Claude» schreibt 8 Zeichen alle 30 ms (~270 Zeichen/s)
TEXT = ("Guten Abend! Heute war ein ruhiger Tag, MoveEye hat nur zweimal eine Katze gesehen. Morgen soll es regnen, "
        "nimm also einen Schirm mit.\n\n"
        "Zum Garten: Die Tomaten brauchen jetzt viel Wasser. Giesse sie am besten am Morgen, dann verdunstet weniger. "
        "Die Bohnen sind bald reif; schau am Wochenende nach.\n\n"
        "- Erstens den Schlauch prüfen.\n- Zweitens die Kanne füllen.\n\n"
        "Das war alles für heute. Gute Nacht und bis morgen!")


def laden(datei, tmp):
    os.environ["MOTIONWATCH_HOME"] = tmp
    g = {"__name__": "claude_stimme_test", "__file__": os.path.abspath(datei)}
    with open(datei, encoding="utf-8") as f:
        src = f.read()
    i = src.rfind('\nif __name__ == "__main__":')
    exec(compile(src[:i] if i > 0 else src, datei, "exec"), g)
    g["DATA_DIR"] = tmp
    g["log_event"] = lambda *x, **k: None
    g["_ORIG"] = {k: g[k] for k in ("piper_ready", "piper_synth", "_sound_play_639zzb", "sim_speaker") if k in g}
    return g


def ersatz(g, tmp, synth_log):
    """Ersatz-Piper (rechnet FEST + PRO_ZEICHEN pro Zeichen) und Ersatz-Lautsprecher (spielt die Dauer der WAV)"""
    C, SOUND = g["CFG"], g["SOUND"]
    C.update(lang="de", tts_engine="auto", tts_voice_de="de_DE-thorsten-medium")
    g["piper_ready"] = lambda lang=None: True
    g["sim_speaker"] = lambda: False
    plays = []

    def synth(text, vid, out, speed=None):
        synth_log.append((time.time(), text))
        time.sleep(FEST + PRO_ZEICHEN * len(text))
        sp = float(C.get("tts_speed") if speed is None else speed)
        n = int(16000 * TON_ZEICHEN * len(text) / max(0.5, sp))
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\x01\x00" * n)
        return True, "", {"ms": 1}
    g["piper_synth"] = synth

    def play(kind=None, seconds=None, volume=None, reason="test"):
        try:
            with wave.open(g["TTS"]["file"]) as w:
                dur = w.getnframes() / float(w.getframerate())
        except Exception:
            dur = 1.0
        with g["_SOUND_LOCK"]:
            SOUND["gen"] += 1; gen = SOUND["gen"]; SOUND.update(playing=False, kind="tts")
        rec = {"text": g["TTS"].get("text"), "on": None, "off": None}
        plays.append(rec)

        def run():
            time.sleep(START_S)
            with g["_SOUND_LOCK"]:
                if SOUND["gen"] != gen:
                    return
                SOUND["playing"] = True
            rec["on"] = time.time()
            t = time.time()
            while time.time() - t < dur:
                if SOUND["gen"] != gen:
                    break
                time.sleep(0.005)
            with g["_SOUND_LOCK"]:
                if SOUND["gen"] == gen:
                    SOUND["playing"] = False
            rec["off"] = time.time()
        threading.Thread(target=run, daemon=True).start()
        return True, ""
    g["_sound_play_639zzb"] = play
    return plays


def schreiben(j, text, stop=None):
    """«Claude» schreibt die Antwort Stück für Stück in den Auftrag j"""
    n, dt = SCHREIBEN
    for k in range(0, len(text), n):
        if stop and stop[0]:
            break
        if j.get("t_first") is None:
            j["t_first"] = time.time()
        j["text"] += text[k:k + n]
        time.sleep(dt)
    j["fin"] = True


def messen(g, tmp):
    """eine lange Antwort am Lautsprecher vorlesen, während sie geschrieben wird -> (Pausen ms, erster Ton ms, Stücke, Rechnungen)"""
    synth_log = []
    plays = ersatz(g, tmp, synth_log)
    j = {"text": "", "fin": False, "t_first": None}
    th = threading.Thread(target=schreiben, args=(j, TEXT), daemon=True)
    th.start()
    n = g["ccv_say_job"](j, "de")
    t = time.time()
    while plays and plays[-1]["off"] is None and time.time() - t < 30:
        time.sleep(0.02)
    on = [p for p in plays if p["on"]]
    gaps = [int((on[k + 1]["on"] - on[k]["off"]) * 1000) for k in range(len(on) - 1)]
    first = int((on[0]["on"] - j["t_first"]) * 1000) if on else -1
    return {"gaps": gaps, "first": first, "n": n, "said": [p["text"] for p in plays], "synth": [x[1] for x in synth_log],
            "units": g["ccv_units"](TEXT, True, "de")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--vorher", default="", help="ältere MoveEye-Datei: dieselbe Messung zum Vergleich")
    ap.add_argument("--nur-messen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    mw = a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                           key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    tmp = tempfile.mkdtemp(prefix="mw_stimme_test_")
    try:
        g = laden(mw, tmp)
        if a.nur_messen:
            print("MESSUNG " + json.dumps(messen(g, tmp)))
            return 0
        return pruefen(g, tmp, mw, a.vorher)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pruefen(g, tmp, mw, vorher):
    fails = []

    def ok(cond, text):
        print(("✓ " if cond else "✗ ") + text, flush=True)
        if not cond:
            fails.append(text)

    # 1. früher anfangen ---------------------------------------------------------------------------------------------------------
    U = g["ccv_units"]
    full = U(TEXT, True, "de")
    ok(full[:3] == ["Guten Abend!", "Heute war ein ruhiger Tag, MoveEye hat nur zweimal eine Katze gesehen.",
                    "Morgen soll es regnen, nimm also einen Schirm mit."], "ein Satz = ein Stück: %s" % full[:3])
    first_at = next((k for k in range(1, len(TEXT)) if U(TEXT[:k], False, "de")), -1)
    ok(0 < first_at <= len("Guten Abend! "), "erster Satz schon nach %d Zeichen (vorher: erst am Zeilenende, %d Zeichen)"
       % (first_at, TEXT.find("\n")))
    bad = [k for k in range(1, len(TEXT)) if U(TEXT[:k], False, "de") != full[:len(U(TEXT[:k], False, "de"))]]
    ok(not bad, "stabil: kein gesprochenes Stück ändert sich bei mehr Text (%d Anfänge geprüft)" % (len(TEXT) - 1))
    lang = "Ein sehr langer Satz ohne Punkt, der immer weiter geht und weiter, damit die Stimme nach einem Komma schon anfangen kann, auch wenn"
    ok(len(U(lang, False, "de")) >= 1 and U(lang, False, "de")[0].endswith(","), "langer Satz: Stück nach einem Komma, bevor der Satz fertig ist")

    # 2. vorausrechnen + messen ------------------------------------------------------------------------------------------------------
    m = messen(g, tmp)
    gaps = m["gaps"]
    med = int(statistics.median(gaps)) if gaps else -1
    ok(m["said"] == m["units"] and m["n"] == len(m["units"]), "alle %d Sätze der Reihe nach gesprochen" % len(m["units"]))
    ok(len(m["synth"]) == len(set(m["synth"])) == len(m["units"]), "kein Satz doppelt gerechnet (%d Rechnungen)" % len(m["synth"]))
    # the first pause may be longer: the 2nd sentence is still being written / computed while the very short 1st one plays
    ok(gaps and med <= 150 and max(gaps[1:] or [0]) <= 250, "Pause zwischen Sätzen: Median %d ms, max %d ms (%s)" % (med, max(gaps or [0]), gaps))
    st = g["ccv_view"]().get("stat") or {}
    ok(st.get("n") == len(m["units"]) and st.get("first_ms") is not None, "gemessen auch in MoveEye selbst (Zustand voice.stat): %s" % st)
    ok(0 <= m["first"] <= 1500, "erster Ton %d ms nach dem ersten Text von Claude" % m["first"])
    PA = g["PIPER_AHEAD"]
    ok(PA["made"] >= len(m["units"]) - 2, "vorausgerechnet: %d Sätze, gewartet %d×" % (PA["made"], PA["waited"]))

    # 3. Stopp leert die Warteschlange ---------------------------------------------------------------------------------------------
    plays = ersatz(g, tmp, [])
    g["CCV"].update(talking=False, cut=False)
    j = {"text": TEXT, "fin": True, "t_first": time.time()}
    th = threading.Thread(target=g["ccv_say_job"], args=(j, "de"), daemon=True)
    th.start()
    t = time.time()
    while len([p for p in plays if p["on"]]) < 2 and time.time() - t < 10:
        time.sleep(0.01)
    g["piper_ahead"](["Stopp-Satz %d ist neu." % k for k in range(4)], "de")   # as when Claude writes faster than the voice
    ok(len(PA["q"]) >= 1, "vor dem Stopp: %d Sätze in der Warteschlange" % len(PA["q"]))
    n_before = len(plays)
    g["claude_voice_cut"]("test")
    ok(not PA["q"], "Stopp: Warteschlange sofort leer")
    th.join(5)
    time.sleep(0.5)
    ok(len(plays) == n_before and not g["SOUND"]["playing"], "nach dem Stopp kein weiterer Satz (%d)" % len(plays))

    # 4. Handy: Stück n rechnet n+1 voraus --------------------------------------------------------------------------------------------
    syn = []
    ersatz(g, tmp, syn)
    g["piper_ahead_clear"]()
    txt = "Eins ist hier. Zwei kommt danach. Drei am Schluss."
    ok_, err, x = g["ccv_phone_piece"](txt, True, 0, "de")
    ok(ok_ and x.get("say") == "Eins ist hier." and x.get("more"), "Handy: Stück 0 mit Text (%s)" % x.get("say"))
    t = time.time()
    while (PA["q"] or PA["busy"]) and time.time() - t < 5:
        time.sleep(0.01)
    ok_, err, x = g["ccv_phone_piece"](txt, True, 1, "de")
    syn = [s_[1] for s_ in syn]
    ok(ok_ and x.get("say") == "Zwei kommt danach." and syn.count("Zwei kommt danach.") == 1 and "Drei am Schluss." in syn,
       "Handy: Stück 1 kam aus dem Vorausrechnen (nicht doppelt), Stück 2 auch schon gerechnet (%s, %s)" % (x.get("say") or err, syn))
    g["piper_ahead"](["Noch ein Satz zum Abbrechen.", "Und noch einer."], "de")
    from flask import Flask, Response, request, g as fg
    app = Flask("t")

    @app.before_request
    def adm():
        fg.role = "admin"; fg.appkey = None
    reply = lambda o, c=200: Response(json.dumps(o, default=str), status=c, mimetype="application/json")
    for fn in g["ROUTE_HOOKS"]:                                # 4.72.0 (P8a): all routes of the later parts, as WebStream.start
        fn(app, reply, lambda: request.get_json(force=True, silent=True) or {})
    r = app.test_client().post("/api/claude/hush", json={"ahead": 1})
    ok(r.status_code == 200 and not PA["q"], "/api/claude/hush {ahead: 1}: Warteschlange leer (Handy-Stopp)")

    # 5. Tempo ab Werk 1,15 ---------------------------------------------------------------------------------------------------------
    C = g["CFG"]
    ok(g["DEFAULTS"]["tts_speed"] == 1.15, "Tempo ab Werk 1,15")
    C["tts_speed"] = 1.0
    ok(g["piper_speed_migrate"]({"tts_speed": 1.0}) and C["tts_speed"] == 1.15, "ältere Einstellung mit dem alten Wert ab Werk 1,0 → 1,15")
    C["tts_speed"] = 0.85
    ok(not g["piper_speed_migrate"]({"tts_speed": 0.85}) and C["tts_speed"] == 0.85, "eigene Wahl 0,85 bleibt")
    C["tts_speed"] = 1.0
    ok(not g["piper_speed_migrate"]({"tts_speed": 1.0, "tts_speed_v": 2}) and C["tts_speed"] == 1.0, "1,0 nach der Umstellung gewählt: bleibt")

    # 6. die Selbsttests der betroffenen Teile; der Spieler im Browser (Web Audio, lückenlos, echter Pegel für den Mund) ---------------
    C["tts_speed"] = 1.15
    g.update(g["_ORIG"])                                       # the real Piper functions back (the self-tests check «no voice loaded»)
    for name in ("piper_selftest", "ccv_selftest", "ccg_selftest", "ccr_selftest"):
        try:
            ok(True, "Selbsttest %s: %s" % (name, str(g[name]())[:90]))
        except Exception as e:
            ok(False, "Selbsttest %s: %s %s" % (name, type(e).__name__, str(e)[:300]))
    js = g.get("MW_VOICE_JS") or ""
    ok(all(x in js for x in ("decodeAudioData", "createAnalyser", "queue: queue", "level: level", "TEND = t0 + ab.duration")),
       "MWVoice: Stücke vorab dekodiert, auf einer Zeitachse ohne Lücke, Pegel aus dem Analyser")
    page = g["render_page"](g["CLAUDE_CHAT_PAGE"], "more")
    ok(("sayWA" in page and "ahead: 1" in page and "MWVoice.level()" in page),
       "Chat-Seite: Web-Audio-Warteschlange (sayWA), Stopp leert die Warteschlange, Mund folgt dem echten Ton")

    # vorher / nachher ---------------------------------------------------------------------------------------------------------
    print("NACHHER: Pause zwischen Sätzen Median %d ms (min %d, max %d), erster Ton %d ms nach dem ersten Text, %d Sätze"
          % (med, min(gaps or [0]), max(gaps or [0]), m["first"], len(m["units"])), flush=True)
    if vorher:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--datei", vorher, "--nur-messen"], capture_output=True, text=True, timeout=300)
        line = next((x for x in r.stdout.splitlines() if x.startswith("MESSUNG ")), "")
        if line:
            v = json.loads(line[8:])
            vg = v["gaps"]
            print("VORHER:  Pause zwischen Sätzen Median %d ms (min %d, max %d), erster Ton %d ms nach dem ersten Text, %d Stücke"
                  % (int(statistics.median(vg)) if vg else -1, min(vg or [0]), max(vg or [0]), v["first"], len(v["said"])), flush=True)
        else:
            print("VORHER: keine Messung (%s)" % (r.stderr.strip().splitlines() or ["?"])[-1])
    with g["PIPER"]["lock"]:
        g["piper_worker_stop"]()
    print("OK" if not fails else "%d Fehler" % len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
