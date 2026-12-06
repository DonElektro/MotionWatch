#!/usr/bin/env python3
"""Test Eigennamen in der Spracherkennung (Teil 639zzzzk_blinki_namen) – ohne Netz, mit Ersatz-«whisper-cli».

  Korrektur  stn_fix: «Movie» / «Move Eye» / «Mofa» … → MoveEye, «Blinky» → Blinki, «Klaut» → Claude (de / fr / it / rm / en) –
             nur mit MoveEye-Bezug, am Satzanfang oder als Anrede; nie «einen Movie», «aufs Klo», «movie.mp4», «Movie-Abend».
  Einstellung stn_names (Experte, nur Administrator): eigene Namen, Prüfung, Hinweis in 5 Sprachen.
  Whisper   der Aufruf von whisper-cli enthält «--prompt MoveEye, Blinki, Claude, Rucksack.»; nur der Hinweis zurück = nichts verstanden;
             die Cloud bekommt das Feld «prompt»; Ergebnis korrigiert.
  Regel     «🤖 Claude/📏 Regeln/Namen.md» wird angelegt, nie überschrieben, gelöscht kommt sie nicht wieder.
  Führer    Text aus der Spracherkennung des Browsers («voice») wird korrigiert, getippter nicht.

  python3 werkzeuge/namen_sprache_test.py [--datei X.py]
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
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER

TEIL = r'''
import json, os, re, sys, time
import numpy as np
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_stn", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
C.update(lang="de", tausch_on=True, claude_files_on=True, claude_mem_on=True)
fix = ns["stn_fix"]
# ---- the correction: positive
POS = [
    ("Movie, wie voll ist der Akku?", "MoveEye, wie voll ist der Akku?", "de"),
    ("Hallo Mofa, schalte das Licht ein", "Hallo MoveEye, schalte das Licht ein", "de"),
    ("Was kann Move Eye alles?", "Was kann MoveEye alles?", "de"),
    ("Was kann move-eye alles?", "Was kann MoveEye alles?", "de"),
    ("Wo stelle ich bei Muvi die Kamera ein?", "Wo stelle ich bei MoveEye die Kamera ein?", "de"),
    ("Ist bei Moviey der Schutz an?", "Ist bei MoveEye der Schutz an?", "de"),
    ("Move I, wie spät ist es?", "MoveEye, wie spät ist es?", "de"),
    ("Movie wie spät ist es", "MoveEye wie spät ist es", "de"),
    ("Hey Blinky, wie geht es dir?", "Hey Blinki, wie geht es dir?", "de"),
    ("Blinkie, was ist neu?", "Blinki, was ist neu?", "de"),
    ("Klaut, zeig mir die Einstellungen", "Claude, zeig mir die Einstellungen", "de"),
    ("Kann Clod die Alarme lesen?", "Kann Claude die Alarme lesen?", "de"),
    ("Frag Klo wegen der Kamera", "Frag Claude wegen der Kamera", "de"),
    ("Est-ce que Movie a une caméra thermique ?", "Est-ce que MoveEye a une caméra thermique ?", "fr"),
    ("Salut Blinky, quelle heure est-il ?", "Salut Blinki, quelle heure est-il ?", "fr"),
    ("Come si imposta l'allarme su Mofa?", "Come si imposta l'allarme su MoveEye?", "it"),
    ("Ciao Muvi, accendi la luce", "Ciao MoveEye, accendi la luce", "it"),
    ("Allegra Movie, co va il apparat?", "Allegra MoveEye, co va il apparat?", "rm"),
    ("How do I change the camera settings in Movie?", "How do I change the camera settings in MoveEye?", "en"),
    ("Hello Movie, is the alarm on?", "Hello MoveEye, is the alarm on?", "en"),
    ("Does Move Eye have a thermal camera?", "Does MoveEye have a thermal camera?", "en"),
    ("Please ask Clod about the device", "Please ask Claude about the device", "en"),
]
for a, b, L in POS:
    got = fix(a, L)
    ok(got == b, "Korrektur %s: «%s» → «%s»" % (L, a, got))
# ---- negative: in doubt nothing changes
NEG = [
    ("Heute Abend schauen wir einen Movie", "de"), ("Ich muss schnell aufs Klo", "de"), ("Wer klaut mein Velo?", "de"),
    ("Mein Bruder fährt ein Mofa", "de"), ("Das Klo ist hinten links", "de"), ("Spiel movie.mp4 ab", "de"),
    ("Heute ist Movie-Abend im Zelt", "de"), ("Wir haben einen Movie mit der Kamera gefilmt", "de"), ("The movie was great", "en"),
    ("We watched a movie yesterday", "en"), ("On regarde un movie ce soir", "fr"), ("Guardiamo un Movie stasera", "it"),
    ("Klo ist gleich da vorne", "de"), ("Klaut die Kinder nicht", "de"), ("Die Datei /home/movie/x liegt dort", "de"),
    ("", "de"), ("MoveEye, wie spät ist es?", "de"),
]
for a, L in NEG:
    got = fix(a, L)
    ok(got == a, "bleibt %s: «%s»%s" % (L, a, "" if got == a else " → «%s»" % got))
# ---- the own names (setting, expert, only the administrator)
ok(C["stn_names"] == "" and "stn_names" in ns["USER_SETTINGS_DENY"] and "stn_names" in ns["APPKEY_DENY_KEYS"]
   and "stn_names" not in ns["SIMPLE_KEYS"], "Einstellung: leer ab Werk, nur Experte, nur Administrator")
ok(any(t[1] == "stn_names" and t[0] == "Microphone" for t in ns["TEXTS"]) and "Microphone" in ns["SECTIONS"], "Einstellung unter «Mikrofon»")
ok(ns["set_text"]("stn_names", "ohne Doppelpunkt")[0] is False and ns["set_text"]("stn_names", "x" * 700)[0] is False, "falsche Eingabe abgelehnt")
ok(ns["set_text"]("stn_names", "MoveEye: Moovie; Zelti: Zeltie, Zeltli")[0] is True, "eigene Namen gespeichert")
ok(fix("Moovie, ist der Schutz an?", "de") == "MoveEye, ist der Schutz an?" and fix("Hoi Zeltli, wie gehts?", "de") == "Hoi Zelti, wie gehts?"
   and fix("Movie, Akku?", "de") == "MoveEye, Akku?", "eigene Namen wirken, die mitgelieferten bleiben")
ok("Zelti" in ns["stn_prompt"]("de"), "eigene Namen im Hinweis")
ns["set_text"]("stn_names", "")
for k in ("Speech recognition: own names (name: variant, variant; …)", ns["SET_HELP"]["stn_names"][0],
          "own names: «name: variant, variant», several with «;» (at most 600 characters)"):
    ok(ns["DE"].get(k) and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")) and "ß" not in ns["DE"][k], "Text in 5 Sprachen: %s" % k[:40])
ok(ns["stn_prompt"]("de") == "MoveEye, Blinki, Claude, Rucksack." and ns["stn_prompt"]("fr") == "MoveEye, Blinki, Claude, sac à dos."
   and ns["stn_prompt"]("it").endswith("zaino.") and ns["stn_prompt"]("en").endswith("backpack.") and ns["stn_prompt"]("rm").endswith("Rucksack."),
   "Hinweis: %s" % ns["stn_prompt"]("de"))
# ---- whisper-cli gets the hint (fake whisper)
K.fake_stt_model(ns["DATA_DIR"])
ok(ns["blinki_stt_engine"]()[0] == "whisper", "Ersatz-whisper-cli bereit")
sr = 16000
t = np.arange(int(1.2 * sr)) / sr
pcm = (0.3 * np.sin(2 * np.pi * 300 * t) * 32767).astype("<i2").tobytes()
os.environ["FAKE_WHISPER_SAY"] = " Movie, wie laut ist die Sirene?"
txt, e = ns["blinki_stt_pcm"](pcm, "de")
log = [json.loads(x) for x in open(os.environ["FAKE_WHISPER_LOG"])]
av = log[-1]["argv"]
ok("--prompt" in av and av[av.index("--prompt") + 1] == "MoveEye, Blinki, Claude, Rucksack.", "whisper-cli mit --prompt «%s»" % (av[av.index("--prompt") + 1] if "--prompt" in av else "-"))
ok(av[av.index("-l") + 1] == "de", "Sprache weiter -l de")
ok(txt == "MoveEye, wie laut ist die Sirene?" and e == "", "Erkennung korrigiert: «%s»" % txt)
txt, e = ns["blinki_stt_pcm"](pcm, "fr")
av = [json.loads(x) for x in open(os.environ["FAKE_WHISPER_LOG"])][-1]["argv"]
ok(av[av.index("--prompt") + 1].endswith("sac à dos."), "Hinweis in der Sprache der Seite (fr)")
os.environ["FAKE_WHISPER_SAY"] = " MoveEye, Blinki, Claude, Rucksack."
txt, e = ns["blinki_stt_pcm"](pcm, "de")
ok(txt == "" and e == "nothing understood", "nur der Hinweis zurück = nichts verstanden")
os.environ["FAKE_WHISPER_SAY"] = ""
# ---- the cloud gets «prompt» (the request is caught before it leaves)
sent = {}
class FakeConn:
    def __init__(self, *a, **k): pass
    def request(self, m, p, b, h): sent["body"] = b
    def getresponse(self):
        class R:
            status = 200
            def read(self, n): return json.dumps({"text": "Hallo Blinky, wie spät ist es?"}).encode()
        return R()
    def close(self): pass
ns["_bhttp"].HTTPSConnection = FakeConn
C.update(blinki_cloud_on=True, blinki_cloud_url="https://api.example.invalid/v1", blinki_cloud_key="sk-test", blinki_cloud_model="m",
         blinki_cloud_fmt="openai", blinki_cloud_stt="whisper-1")
ns["blinki_cloud_fmt"] = lambda: "openai"
ns["blinki_cloud_ready"] = lambda *a: True
txt, e = ns["blinki_stt_pcm"](pcm, "de")
ok(b'name="prompt"\r\n\r\nMoveEye, Blinki, Claude, Rucksack.' in sent.get("body", b""), "Cloud: Feld «prompt»")
ok(txt == "Hallo Blinki, wie spät ist es?", "Cloud: Ergebnis korrigiert «%s»" % txt)
C.update(blinki_cloud_on=False)
# ---- the rule «📏 Regeln/Namen.md»
RU = ns["CCM_RULES"]
def find():
    return ns["ccf_find"](ns["ccf_folder"]([RU]), "Namen.md")
def body():
    m = find()
    return open(ns["ccf_bin"](ns["_tz_load"](), m), encoding="utf-8").read() if m else None
ok(ns["ccf_ensure"]() and find() is not None, "Regel «🤖 Claude/📏 Regeln/Namen.md» angelegt")
b = body() or ""
ok(b.startswith("Das Gerät und Programm heisst MoveEye.") and "«Move I»" in b and "«Klaut», «Clod», «Klo»" in b and "ß" not in b, "Inhalt der Regel")
ok(ns["ccf_write"](RU + "/Namen.md", "Meine eigene Fassung.", overwrite_ok=True, who="admin")[0], "Besitzer ändert die Regel")
ns["ccf_ensure"](); ns["ccm_ensure_dirs"]()
ok(body() == "Meine eigene Fassung.", "geänderte Regel nie überschrieben")
r = ns["ccf_do_delete"](RU + "/Namen.md", who="admin")
ok(r[0] and find() is None, "Besitzer löscht die Regel (%s)" % (r[1],))
ns["ccf_ensure"](); ns["ccm_ensure_dirs"]()
ok(find() is None, "gelöscht: kommt nicht wieder")
# a fresh backpack (no mark) with an own Namen.md: kept
root = ns["_tz_load"]()
os.remove(os.path.join(root, ".ccm_namen_regel"))
ns["CCM"]["names_busy"] = True                     # the owner's file came first (ccf_write itself would make the rule)
ns["ccf_write"](RU + "/Namen.md", "Von Hand.", who="admin")
ns["CCM"]["names_busy"] = False
ns["ccm_ensure_dirs"]()
ok(body() == "Von Hand." and os.path.exists(os.path.join(root, ".ccm_namen_regel")), "vorhandene Datei ohne Marke: bleibt, Marke gesetzt")
rules, mems, left = ns["ccm_collect"]()
ok(any(r["name"] == "Namen.md" for r in rules), "die Regel geht mit jeder Nachricht an Claude")
# ---- the guide: spoken text is corrected on the server, typed text not
py, js = ns["FUEHRER_PY"], ns["FUEHRER_JS"]
i = py.find('@app.route("/api/fuehrer/ask"')
ok(i > 0 and re.search(r'if d\.get\("voice"\) and isinstance\(q, str\):\s+q = stn_fix\(q, L\)', py[i:i + 900]) is not None
   and "fue_ask(d.get(\"sid\"), q," in py[i:i + 900], "Führer: gesprochener Text wird auf dem Server korrigiert")
ok("send(true)" in js and "send(false)" in js and "voice: voice === true ? 1 : 0" in js, "Führer: 🎙 schickt «voice», Tippen nicht")
print("RESULT " + json.dumps(K.FEHLER))
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Namen in der Spracherkennung · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_stn_")
    try:
        env = dict(K.env_for(tmp, os.path.join(tmp, "home")), KI_HIER=HIER, KI_TMP=tmp, FAKE_WHISPER_LOG=os.path.join(tmp, "whisper.log"))
        K.make_whisper(tmp)
        p = subprocess.run([sys.executable, "-c", TEIL, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
        print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
        m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
        if not m:
            FEHLER.append("abgebrochen"); print((p.stderr or "")[-4000:])
        else:
            FEHLER.extend(json.loads(m.group(1)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Namen in der Spracherkennung: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
