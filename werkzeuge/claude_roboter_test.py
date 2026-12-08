#!/usr/bin/env python3
"""Test «Claude als Gesicht» mit Bildern und Fragebogen per Stimme (Teil 639zzzzk_claude_zzzzzz_roboter) – Ersatz-Cloud, nie das echte
Internet, keine echte Stimme.

  A) nur der Erkenner aus quelle/ (schnell, ohne das ganze Programm): gesprochene Antworten in 5 Sprachen – Zahlen, Ordnungszahlen,
     «die letzte», «alle», Text einer Möglichkeit, «eins und drei», mehrere Fragen mit «dann» / Komma, eigener Satz, zu hohe Zahl,
     zwei bei Einfachauswahl, «Los» / «Noch nicht», «OK» / «nicht OK» / «ergänzen», lange Sätze gehen an Claude, Wörter nur in ihrer Sprache.
  B) im eigenen Prozess mit der gebauten Datei: Gesicht-Modus – Systemtext (sagen, was gezeigt wird; Karte wird vorgelesen), Vorlese-Text
     der Karte nach der Antwort (Ankündigung, Fragen mit «Eins: …», Schlussfrage), unklare Antwort → MoveEye fragt selbst nach (keine Cloud),
     «los» per Stimme → Karte beantwortet BEVOR Claude die Fragen stellt, Runde 1 (3 Fragen, Mehrfachauswahl, eigener Satz), «eins und zwei»
     bei Einfachauswahl → nachfragen, Runde 2, «nicht OK»; ausserhalb des Gesicht-Modus unverändert; Seite mit MWROBO; Selbsttests.

  python3 werkzeuge/claude_roboter_test.py [--datei X.py] [--nur a,b]
"""
import argparse
import ast
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
TEIL = os.path.join(REPO, "quelle", "639zzzzk_claude_zzzzzz_roboter.py")
FEHLER = []


def ok(cond, msg):
    print("  %s %s" % ("ok " if cond else "FEHLER", msg), flush=True)
    if not cond:
        FEHLER.append(msg)


def erkenner():
    """the piece «# >>> parser … # <<< parser» of CLAUDE_ROBO_PY, run alone"""
    tree = ast.parse(open(TEIL, encoding="utf-8").read())
    src = next(n.value.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CLAUDE_ROBO_PY")
    i, j = src.index("# >>> parser"), src.index("# <<< parser")
    ns = {"re": re, "unicodedata": unicodedata}
    exec(compile(src[i:j], "parser", "exec"), ns)
    return ns


Q2 = {"opts": [{"t": "Am Fluss"}, {"t": "Am See"}], "multi": False}
Q3 = {"opts": [{"t": "Zelt"}, {"t": "Kocher"}, {"t": "Karte"}], "multi": True}
Q4 = {"opts": [{"t": "Pi-Claude"}, {"t": "Koordinator"}, {"t": "Ich selbst"}, {"t": "Niemand"}], "multi": False}
QM = {"opts": [{"t": "Morgen"}, {"t": "Übermorgen"}], "multi": False}
QT = {"opts": [{"t": "Ein Tag"}, {"t": "Zwei Tage"}, {"t": "Drei Tage"}], "multi": False}


def teil_a():
    print("A) Erkenner der gesprochenen Antworten (5 Sprachen)", flush=True)
    P = erkenner()
    pick, go, final, rnd, ans = P["ccr_pick"], P["ccr_go"], P["ccr_final"], P["ccr_round"], P["ccr_answer"]

    def sel(text, q, L, want):
        s, o, why = pick(text, q, L)
        ok(s == want, "%s «%s» → %s (%s)" % (L, text, want, s if s is not None else why))

    def why(text, q, L, want):
        s, o, w = pick(text, q, L)
        ok(s is None and w == want, "%s «%s» → nachfragen %s (%s)" % (L, text, want, w or s))
    # Deutsch
    for t, q, w in (("die erste", Q2, [0]), ("zwei", Q2, [1]), ("Nummer 2", Q2, [1]), ("2.", Q2, [1]), ("die Zweite bitte", Q2, [1]),
                    ("die letzte", Q3, [2]), ("eins und drei", Q3, [0, 2]), ("die erste und die dritte", Q3, [0, 2]), ("alle", Q3, [0, 1, 2]),
                    ("am See", Q2, [1]), ("Fluss", Q2, [0]), ("Übermorgen", QM, [1]), ("morgen", QM, [0]), ("zwei Tage", QT, [1]),
                    ("ich nehme die vierte", Q4, [3]), ("Pi-Claude", Q4, [0]), ("Zelt und Karte", Q3, [0, 2])):
        sel(t, q, "de", w)
    why("eins und zwei", Q2, "de", "one")
    why("alle", Q2, "de", "one")
    why("die vierte", Q2, "de", "range:2")
    why("hm", Q2, "de", "which")
    why("in", Q2, "de", "which")                                   # «in» is «one» only in Rumantsch
    s, o, w = pick("mein Bruder macht das", Q4, "de")
    ok(s == [] and o == "mein Bruder macht das", "eigener Satz als eigene Antwort (%s, %s)" % (s, o))
    s, o, w = pick("die erste, weil es näher am Wasser ist", Q2, "de")
    ok(s == [0] and "näher" in o, "Wahl + Begründung: beides (%s, %s)" % (s, o))
    # English
    for t, q, w in (("the first one", Q2, [0]), ("two", Q2, [1]), ("the second one", Q2, [1]), ("one and three", Q3, [0, 2]),
                    ("option one", Q2, [0]), ("the last", Q3, [2]), ("all of them", Q3, [0, 1, 2]), ("number 2", Q2, [1]), ("2nd", Q2, [1])):
        sel(t, q, "en", w)
    why("one and two", Q2, "en", "one")
    # Français
    for t, q, w in (("la première", Q2, [0]), ("deux", Q2, [1]), ("un et trois", Q3, [0, 2]), ("la deuxième", Q2, [1]), ("toutes", Q3, [0, 1, 2]),
                    ("la dernière", Q3, [2]), ("le 1er", Q2, [0]), ("numéro deux s'il te plaît", Q2, [1])):
        sel(t, q, "fr", w)
    # Italiano
    for t, q, w in (("la prima", Q2, [0]), ("due", Q2, [1]), ("uno e tre", Q3, [0, 2]), ("la seconda", Q2, [1]), ("tutte", Q3, [0, 1, 2]),
                    ("l'ultima", Q3, [2]), ("la terza", Q3, [2])):
        sel(t, q, "it", w)
    why("prima", Q2, "de", "which")                                # «prima» is «first» only in Italian
    # Rumantsch
    for t, q, w in (("l’emprima", Q2, [0]), ("dus", Q2, [1]), ("in e trais", Q3, [0, 2]), ("la segunda", Q2, [1]), ("tuts", Q3, [0, 1, 2]),
                    ("l'ultima", Q3, [2]), ("la terza", Q3, [2]), ("in", Q2, [0])):
        sel(t, q, "rm", w)
    # several questions in one round
    for t, L, w in (("die erste, dann eins und drei", "de", [[0], [0, 2]]), ("die erste dann die letzte", "de", [[0], [2]]),
                    ("the second, then all", "en", [[1], [0, 1, 2]]), ("la première, puis deux", "fr", [[0], [1]]),
                    ("la prima, poi uno e tre", "it", [[0], [0, 2]]), ("l'emprima, lura dus", "rm", [[0], [1]]), ("eins, dann zwei und drei", "de", [[0], [1, 2]])):
        s, o, wy = rnd(t, [Q2, Q3], L)
        ok(s == w, "%s Runde «%s» → %s (%s)" % (L, t, w, s if s is not None else wy))
    s, o, wy = rnd("zwei", [Q2, Q3], "de")
    ok(s is None and wy == "each", "Runde: nur eine Antwort für zwei Fragen → nachfragen (%s)" % wy)
    s, o, wy = rnd("die erste, dann Teppich", [Q2, Q3], "de")
    ok(s is None and wy == "each", "Runde: eine Antwort unklar → nachfragen (%s)" % wy)
    # «Go» / «Not yet»
    for t, L, w in (("Los", "de", True), ("los geht's", "de", True), ("ja", "de", True), ("na los", "de", True), ("noch nicht", "de", False),
                    ("später", "de", False), ("nein", "de", False), ("hm", "de", None), ("let's go", "en", True), ("not yet", "en", False),
                    ("later", "en", False), ("c'est parti", "fr", True), ("vas-y", "fr", True), ("pas encore", "fr", False), ("plus tard", "fr", False),
                    ("via", "it", True), ("sì", "it", True), ("andiamo", "it", True), ("non ancora", "it", False), ("più tardi", "it", False),
                    ("vinavant", "rm", True), ("gea", "rm", True), ("anc betg", "rm", False), ("na", "rm", False),
                    ("ich möchte zuerst etwas anderes fragen", "de", "pass"), ("abbrechen", "de", "pass")):
        ok(go(t, L) == w, "%s Ankündigung «%s» → %s (%s)" % (L, t, w, go(t, L)))
    # final question
    for t, L, w in (("OK", "de", "ok"), ("passt", "de", "ok"), ("nicht OK", "de", "no"), ("nein, der Ort stimmt nicht", "de", "no"),
                    ("ergänzen: noch ein Kocher", "de", "more"), ("ja aber bitte mit Kocher", "de", "more"), ("noch ein zweites Zelt mitnehmen", "de", "more"),
                    ("okay", "en", "ok"), ("not ok", "en", "no"), ("add a stove", "en", "more"), ("d'accord", "fr", "ok"), ("pas OK", "fr", "no"),
                    ("ajouter une carte", "fr", "more"), ("va bene", "it", "ok"), ("non OK", "it", "no"), ("aggiungi il fornello", "it", "more"),
                    ("en urden", "rm", "ok"), ("betg OK", "rm", "no"), ("cumplettar cun ina charta", "rm", "more"), ("prima", "de", "ok")):
        v, note, wy = final(t, L)
        ok(v == w, "%s Schlussfrage «%s» → %s (%s %s)" % (L, t, w, v, wy))
    v, note, wy = final("ergänzen", "de")
    ok(v is None and wy == "what", "«ergänzen» ohne Inhalt → «Was soll ergänzt werden?»")
    v, note, wy = final("hm", "de")
    ok(v is None and wy == "final", "Schlussfrage unklar → nachfragen")
    v, note, wy = final("nein, der Ort stimmt nicht", "de")
    ok(note == "nein, der Ort stimmt nicht", "«nicht OK» mit Grund: der Satz geht mit")
    # a whole card
    ok(ans({"stage": "announce"}, "Los", "de") == ({"go": True}, ""), "Karte Ankündigung «Los»")
    ok(ans({"stage": "announce"}, "erzähl mir zuerst einen Witz bitte", "de") == (None, "pass"), "langer anderer Satz geht an Claude")
    ok(ans({"stage": "final"}, "OK", "de") == ({"v": "ok", "note": ""}, ""), "Karte Schlussfrage «OK»")
    ok(ans({"stage": "questions", "qs": [Q2]}, "stopp", "de") == (None, "pass"), "«stopp» geht an Claude")
    a, w = ans({"stage": "questions", "qs": [Q2, Q3]}, "zwei, dann alle", "de")
    ok(a == {"sel": [[1], [0, 1, 2]], "own": ["", ""]}, "Karte Runde: Antwort wie vom Antippen (%s)" % a)


TEIL_B = r'''
import json, os, sys, time, types
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_zeigen_test as S
T = S.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccr_b", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
rec = os.path.join(os.environ["KI_TMP"], "rec"); os.makedirs(rec, exist_ok=True)
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True,
         claude_web_on=False, claude_code_on=False, claude_files_on=False, claude_mem_on=False, claude_info_on=False, claude_cam_on=False,
         claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_video_on=False, record_dir=rec, blinki_rights={})
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["WATCH_REF"]["w"] = types.SimpleNamespace(notifier=None, frame_out=None, frame_raw=None, rec_name="")
logs = []
_le = ns["log_event"]
ns["log_event"] = lambda kind, msg, *a, **k: (logs.append(str(msg)), _le(kind, msg, *a, **k))[1]
def wait(j):
    t = time.time()
    while j is not None and time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j
def face(q, cid="", cards=None):
    j, e = ns["cc_ask"](cid, q, None, "", "de", True, True, cards=cards)
    return wait(j), e
def forms(j):
    return [a for a in (j or {}).get("acts") or [] if a.get("k") == "form"]
def card_of(cid, fid):
    c = ns["cc_load"](cid)
    return next((a for _mi, _ai, a in ns["ccq_forms"](c) if a.get("id") == fid), None)
def last_user(n0):
    """the user's message of the first request after n0 (not a tool_result)"""
    for r in cl.reqs[n0:n0 + 1]:
        for x in (r["body"].get("messages") or [])[::-1]:
            c = x.get("content")
            if x.get("role") != "user" or (isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)):
                continue
            return c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
    return ""
root = ns["_tz_load"]()
S.rucksack(root)
ns["TZ"]["files"] = None
# ---- announce in the face mode
n0 = len(cl.reqs)
j, e = face("XANN plane die Ferien")
cid = j["cid"]
b = cl.reqs[n0]["body"]
ok(j.get("face") is True and "robot face" in b["system"] and "reads a" in b["system"] and "[face:happy]" in b["system"],
   "Gesicht-Modus: Systemtext «sagen was gezeigt wird / Karte wird vorgelesen»")
f = forms(j)
ok(f and f[0]["stage"] == "announce", "Ankündigung als Karte")
txt, fin, _j = ns["ccv_text_of"]({"job": j["id"]})
ok(fin and "Tippe «Los»." in txt and "Fragebogen: Ferien." in txt and "Runden: 2, Fragen: 4." in txt and "Sag «Los» oder «Noch nicht»." in txt,
   "Vorlesen: Antwort + Ankündigung der Karte (%s)" % txt.replace("\n", " | ")[:300])
units = ns["ccv_units"](txt, True, "de")
ok(any("Fragebogen: Ferien" in u for u in units), "Vorlese-Stücke enthalten die Karte")
ok("form" not in ns["cc_job_view"](j), "Antwort ohne Sprach-Antwort: kein «form»")
# ---- unclear -> MoveEye asks itself
n0 = len(cl.reqs)
j2, e = face("hm", cid, True)
ok(j2 and j2.get("model") == "MoveEye" and "Sag «Los» oder «Noch nicht»" in j2["text"] and len(cl.reqs) == n0, "unklar: MoveEye fragt selbst nach, keine Cloud (%s)" % (j2 or {}).get("text"))
ok(not card_of(cid, f[0]["id"]).get("ans"), "Karte bleibt offen")
# ---- «los» by voice
n0 = len(cl.reqs)
j3, e = face("los", cid, True)
cd = card_of(cid, f[0]["id"])
ok(cd.get("ans", {}).get("go") is True and cd["ans"].get("voice") is True, "«los» per Stimme: Karte beantwortet (grau)")
q = last_user(n0)
ok("📋 Los" in q and "🎙 «los»" in q, "Claude bekommt «📋 Los» + den gesprochenen Satz (%s)" % q[:120])
f3 = forms(j3)
ok(f3 and f3[0]["stage"] == "questions" and len(f3[0]["qs"]) == 3, "Fragen kommen (Karte vor Claude beantwortet)")
v = ns["cc_job_view"](j3)
ok(v.get("form", {}).get("id") == f[0]["id"] and v["form"]["ans"].get("go") is True, "Seite erfährt die Sprach-Antwort (form)")
txt, fin, _j = ns["ccv_text_of"]({"job": j3["id"]})
ok("Frage 1: Wo zelten?" in txt and "Eins: Am See (Empfohlen)." in txt and "Mehrere Antworten möglich" in txt and "Antworte der Reihe nach" in txt
   and "Runde 1 von 2." in txt, "Vorlesen: Fragen mit Möglichkeiten (%s)" % txt.replace("\n", " | ")[:400])
# ---- round 1 by voice
n0 = len(cl.reqs)
j4, e = face("die erste, dann eins und drei, dann mein Bruder macht das", cid, True)
q = last_user(n0)
ok("Wo zelten? → Am See" in q and "Zelt; Karte" in q and "✏️ mein Bruder macht das" in q, "Runde 1 per Stimme (%s)" % q[:300])
f4 = forms(j4)
ok(f4 and f4[0]["stage"] == "questions" and f4[0]["round"] == 2, "Runde 2 kommt")
# ---- two for a single choice -> asks again; then by the text of an option
n0 = len(cl.reqs)
j5, e = face("eins und zwei", cid, True)
ok(j5 and j5.get("model") == "MoveEye" and "nur eine Antwort" in j5["text"] and len(cl.reqs) == n0, "zwei bei Einfachauswahl: nachfragen (%s)" % (j5 or {}).get("text"))
j6, e = face("übermorgen", cid, True)
ok("Wann los? → Übermorgen" in last_user(n0), "Antwort mit dem Text der Möglichkeit")
f6 = forms(j6)
ok(f6 and f6[0]["stage"] == "final", "Schlussfrage kommt")
txt, fin, _j = ns["ccv_text_of"]({"job": j6["id"]})
ok("Schlussfrage: Ferien." in txt and "Zelt am See" in txt and "Sag «OK», «nicht OK»" in txt, "Vorlesen: Schlussfrage (%s)" % txt.replace("\n", " | ")[:300])
n0 = len(cl.reqs)
j7, e = face("nicht OK", cid, True)
ok("🏁 Schlussfrage: ❌ Nicht OK" in last_user(n0) and "Gut, dann baue ich es." in (j7 or {}).get("text", ""), "«nicht OK» per Stimme")
ok(card_of(cid, f6[0]["id"]).get("ans", {}).get("v") == "no", "Schlussfrage beantwortet")
# ---- outside the face mode: unchanged
j8, e = face("XANN noch einmal")
cid8, f8 = j8["cid"], forms(j8)
j9, e = ns["cc_ask"](cid8, "los", None, "", "de", False)
wait(j9)
ok(not card_of(cid8, f8[0]["id"]).get("ans"), "ohne Gesicht-Modus: «los» beantwortet die Karte nicht (wie bisher)")
b = cl.reqs[-1]["body"]
ok("robot face" not in b["system"], "ohne Gesicht-Modus: kein Roboter-Systemtext")
C["claude_form_on"] = False
j10, e = face("XANN aus", "", None)
ok(not forms(j10), "Schalter aus: keine Karte")
C["claude_form_on"] = True
# ---- show: Claude knows the kind
n0 = len(cl.reqs)
j11, e = face("Kannst du mir das Video hier im Chat zur Verfügung stellen?")
res = json.dumps([m for r in cl.reqs[n0:] for m in r["body"].get("messages") or []], ensure_ascii=False)
ok("Gus_Scraping_Car_Windows.mp4 (video)" in res, "show: Claude erfährt die Art (Video) für den kurzen Satz")
# ---- page, texts, self-tests
out = ns["render_page"](ns["CLAUDE_CHAT_PAGE"], "more")
ok("window.MWROBO" in out and "/*CCROBO*/" not in out and "mark: mark" in out and "face: !!(window.MWFACE" in out, "Seite: MWROBO + MWCCX.mark")
import re as _re, shutil as _sh, subprocess as _sp
if _sh.which("node"):                                          # the script of the page: no syntax error
    scr = [s for s in _re.findall(r"<script[^>]*>(.*?)</script>", out, _re.S) if "MWROBO" in s]
    pj = os.path.join(os.environ["KI_TMP"], "claude_page.js")
    open(pj, "w", encoding="utf-8").write(scr[0] if scr else "")
    r = _sp.run(["node", "--check", pj], capture_output=True, text=True, timeout=60)
    ok(bool(scr) and r.returncode == 0, "JavaScript der Seite fehlerfrei (node --check) %s" % r.stderr[-300:])
for fn in ("ccr_selftest", "ccz_selftest", "ccg_selftest", "ccv_selftest", "cc_selftest"):
    try:
        ns[fn](); ok(True, "Selbsttest %s" % fn)
    except Exception as e:
        ok(False, "Selbsttest %s: %s %s" % (fn, type(e).__name__, str(e)[:200]))
ok(T.KEY not in "".join(logs) and "mein Bruder" not in "".join(logs), "Schlüssel und Gesprochenes nie im Protokoll")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_b(datei, tmp):
    print("B) im eigenen Prozess: Gesicht-Modus mit Karten per Stimme", flush=True)
    sys.path.insert(0, HIER)
    import ki_test as K
    env = dict(K.env_for(tmp, os.path.join(tmp, "bhome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_B, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil B abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="a,b")
    a = ap.parse_args()
    print("Claude als Gesicht: Bilder und Fragebogen per Stimme", flush=True)
    if "a" in a.nur:
        teil_a()
    if "b" in a.nur:
        datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                                   key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
        print("  Datei: " + os.path.basename(datei), flush=True)
        tmp = tempfile.mkdtemp(prefix="mw_ccr_")
        try:
            teil_b(datei, tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("Claude als Gesicht – Bilder und Fragebogen per Stimme: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
