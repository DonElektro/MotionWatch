#!/usr/bin/env python3
"""Test «Chatten mit Claude»: «MoveEye-Wissen» und Werkzeug «🔎 Wissen nachschlagen» (Teil 639zzzzk_claude_zzzzzzzzzz_nachschlagen) –
Ersatz-Cloud, nie das echte Internet.

  A) im eigenen Prozess: Wissensdatei mit allen Kapiteln (Funktionen, Menüs, Pi-Fenster, Anleitung, Neuerungen, Hardware / Pins, Bau,
     Fehlerkatalog), Version stimmt, geschwärzt; Kapitelverzeichnis, Suche, Kapitel seitenweise, Abschnitt, Grenze ~8000 Zeichen;
     ab Werk an, nur Administrator; Werkzeug über die Haken-Liste CC_TOOL_HOOKS (keine Hülle); ein Gespräch mit der Ersatz-Cloud:
     Satz im Systemtext, Werkzeug angeboten, Aufruf -> Ergebnis zurück an die Cloud, Zeile «🔎» im Chat; aus = nicht angeboten.
  B) über HTTP: Gast gesperrt, Administrator schaltet aus und an (⚙️ Werkzeuge).

  python3 werkzeuge/claude_nachschlagen_test.py [--datei X.py]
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
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY

TEIL_A = r'''
import json, os, re, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_internet_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ckn_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
V = ns["APP_VERSION"]
ok(ns["DEFAULTS"].get("claude_info_on") is True and C.get("claude_info_on") is True, "ab Werk an (ein Schalter mit der früheren MoveEye-Beschreibung)")
ok(all("claude_info_on" in ns[x] for x in ("USER_SETTINGS_DENY", "APPKEY_DENY_KEYS")), "nur Administrator")
ok(ns["CKN_HOOK"] in ns["CC_TOOL_HOOKS"] and "_ckn_sys_hook" in [h.__name__ for h in ns["CC_SYSTEM_HOOKS"]]
   and "_ckn_view_hook" in [h.__name__ for h in ns["CC_VIEW_HOOKS"]], "über die Haken-Listen eingehängt (keine Hülle)")
t0 = time.time()
doc = ns["ckn_doc"]()
ok(len(doc) > 100000, "Wissensdatei erzeugt: %d Zeichen in %.1f s" % (len(doc), time.time() - t0))
for ch in ("# MoveEye-Wissen " + V, "## Überblick", "## Funktionen (alle ", "## Menü Webseite: Leiste und Mehr", "## Menü Webseite: Einstellungen und Unterseiten",
           "## Menü Pi-Fenster: Einstellungs-Gruppen", "## Anleitung", "## Neuerungen", "## Hardware und Pins", "## Bau und Verkabelung", "## Fehlerkatalog"):
    ok(ch in doc, "Kapitel «%s»" % ch)
ok("(nicht verfügbar" not in doc, "kein Kapitel fehlt")
m = re.search(r"## Funktionen \(alle (\d+)\)", doc)
ok(m and int(m.group(1)) > 300, "alle Funktionen der Gästeseite (%s)" % (m.group(1) if m else "?"))
news = doc[doc.find("## Neuerungen"):doc.find("## Hardware und Pins")]
vs = re.findall(r"(?m)^### (\d+\.\d+\.\d+)$", news)
ok(vs and vs[0] == V and len(vs) == len(set(vs)) and vs == sorted(vs, key=lambda v: tuple(map(int, v.split("."))), reverse=True),
   "Neuerungen: neueste zuerst, diese Version oben (%s …)" % ", ".join(vs[:3]))
# der neueste Eintrag kommt wirklich aus der Änderungsliste (bis 5.22.1: 5.18.0 in den ersten 3000 Zeichen - rutscht mit jeder Version weiter)
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(K.__file__))), "quelle", "000_kopf_aenderungen.py"), encoding="utf-8") as f:
    m = re.search(r"(?ms)^  \* %s:(.*?)(?=^  \* )" % re.escape(V), f.read())
soll = re.sub(r"\s+", " ", m.group(1)).strip()[:120] if m else ""
ok(len(soll) > 20 and soll in news[news.find("### " + V):][:400], "Neuerungen: Text dieser Version wie in der Änderungsliste")
ok("Wissen nachschlagen" in doc, "das Wissen nennt das Werkzeug selbst")
ok(re.search(r"(?m)^- GPIO 12: ", doc) and re.search(r"(?m)^- GPIO 26: ", doc), "Pins (gpio_belegt)")
ok("### CAM_NONE: Kein Kamerabild" in doc, "Fehlerkatalog")
ok("(`eco_on`)" in doc and "Einstellungen › Akku & Strom" in doc, "Einstellung mit Schlüssel und Menüweg")
ok("### Schnellstart" in doc or "Schnellstart" in doc, "Anleitung deutsch")
ok("sk-ant-" not in doc and not re.search(r"\b[0-9a-fA-F]{40,}\b", doc) and "claude.ai/artifact/" not in doc, "geschwärzt")
ok(ns["cck_scrub"]("token: geheim1234567890") == "token: •••", "Schwärz-Funktion wiederverwendet")
j = {"lang": "de", "cid": "t", "acts": []}
toc, e = ns["ckn_run"](j, {})
ok(not e and toc.count("\n## ") >= 9 and len(toc) <= ns["CKN_MAX"], "ohne Eingabe: Kapitelverzeichnis (%d Zeichen)" % len(toc))
ok(j["acts"] and j["acts"][-1].get("ic") == "🔎", "Zeile «🔎» im Chat")
for q in ("Akku Stromsparen", "GPIO 12", "Kein Kamerabild", "Wo stelle ich die Sirene ein", "Rucksack"):
    r, e = ns["ckn_run"](j, {"query": q})
    ok(not e and "### " in r and len(r) <= ns["CKN_MAX"], "Suche «%s»: %d Zeichen, erster Treffer %s" % (q, len(r), (re.search(r"(?m)^### (.*)$", r) or [None, "-"])[1][:70]))
r, e = ns["ckn_run"](j, {"query": "GPIO 12"})
ok("GPIO 12:" in r, "Suche «GPIO 12» findet den Pin")
r, e = ns["ckn_run"](j, {"chapter": "Anleitung"})
n = int((re.search(r"Seite 1 von (\d+)", r) or [0, 0])[1])
ok(n > 5 and len(r) <= ns["CKN_MAX"], "Kapitel Anleitung seitenweise (%d Seiten)" % n)
r2, e = ns["ckn_run"](j, {"chapter": "anleitung", "page": n})
ok("Seite %d von %d" % (n, n) in r2 and "weiter mit" not in r2, "letzte Seite")
r, e = ns["ckn_run"](j, {"chapter": "Fehlerkatalog › CAM_NONE: Kein Kamerabild"})
ok(r.startswith("### Fehlerkatalog › CAM_NONE"), "einzelner Abschnitt (%s)" % r[:50])
r, e = ns["ckn_run"](j, {"chapter": "gibtsnicht-xyz"})
ok("Kein Kapitel" in r and "## Anleitung" in r and len(r) <= ns["CKN_MAX"], "unbekanntes Kapitel: Hinweis + Verzeichnis")
# section = the former moveeye_info (same texts, in pages)
for L_, sec in (("de", "overview"), ("en", "overview"), ("de", "menus"), ("de", "settings"), ("de", "hardware"), ("de", "build"), ("de", "help:alarm"), ("de", "alarm")):
    ja = {"lang": L_, "cid": "t", "acts": []}
    r, e = ns["ckn_run"](ja, {"section": sec})
    full = ns["cci_doc"](L_).get(sec if sec in ns["cci_doc"](L_) else "help:" + sec)[1]
    pages = [r]; p_ = 2
    while "weiter mit page=" in pages[-1] and p_ < 60:
        pages.append(ns["ckn_run"](ja, {"section": sec, "page": p_})[0]); p_ += 1
    joined = "\n".join(re.sub(r"\n\n\(Seite \d+ von \d+ von «[^»]*»[^)]*\)$", "", x) for x in pages)
    ok(not e and all(len(x) <= ns["CKN_MAX"] for x in pages) and re.sub(r"\s+", "", joined) == re.sub(r"\s+", "", full),
       "section «%s» (%s): ganzer Text der früheren Beschreibung in %d Seite(n)" % (sec, L_, len(pages)))
    ok(ja["acts"] and ja["acts"][-1].get("k") == "info", "section «%s»: Zeile «🔎 Wissen nachgeschlagen» im Chat" % sec)
r, e = ns["ckn_run"]({"lang": "de", "cid": "t", "acts": []}, {"section": "help:faq"})
ok("Diesen Abschnitt gibt es nicht" not in r and len(r) > 200, "section «help:faq»: «Probleme lösen» ist dabei (Besitzer 22.12.2026)")
ok("## Anleitung" in doc and "### Probleme lösen" in doc and "## Fehlerkatalog" in doc,
   "Wissen: Abschnitt «Probleme lösen» der Anleitung dabei (Besitzer 22.12.2026), Fehlerkatalog auch")
# a conversation with the stand-in cloud
T.SCRIPT["WISSEN"] = [[("text", "Ich schaue nach."), ("tool", "knowledge_search", {"query": "Akku Stromsparen"})], [("text", "Unter Einstellungen › Akku & Strom.")]]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=False)
for k_ in [k for k in C if k.startswith("claude_") and k.endswith("_on") and k != "claude_info_on"]:
    C[k_] = False
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
def ask(q):
    j_, e_ = ns["cc_ask"]("", q, None, "", "de", False)
    t = time.time()
    while j_ is not None and time.time() - t < 90 and not j_.get("fin"):
        time.sleep(0.05)
    return j_, e_
n0 = len(cl.reqs)
j2, e2 = ask("WISSEN: wie spare ich Strom?")
ok(j2 and j2["state"] == "done", "Antwort fertig (%s)" % (e2 or (j2 or {}).get("err")))
rq = [r["body"] for r in cl.reqs[n0:]]
ok(rq and "knowledge_search" in rq[0].get("system", "") and "FIRST look it up" in rq[0].get("system", ""), "Satz im Systemtext")
ok(rq and any(t.get("name") == "knowledge_search" for t in rq[0].get("tools") or []), "Werkzeug angeboten")
ok(rq and not any(t.get("name") == "moveeye_info" for t in rq[0].get("tools") or []) and "moveeye_info" not in rq[0].get("system", ""), "nur EIN Werkzeug: moveeye_info ist aufgegangen")
ok(rq and ("MoveEye " + V) in rq[0].get("system", ""), "Systemtext nennt die Version")
res = [b for b in (rq[-1].get("messages") or [])[-1].get("content") or [] if isinstance(b, dict) and b.get("type") == "tool_result"] if len(rq) > 1 else []
txt = json.dumps(res, ensure_ascii=False)
ok(res and "Akku & Strom" in txt and not res[0].get("is_error"), "Ergebnis zurück an die Cloud (%d Zeichen)" % len(txt))
ok(any(a.get("ic") == "🔎" for a in j2.get("acts") or []), "Zeile «🔎 Wissen nachgeschlagen» im Chat")
ok("Unter Einstellungen" in (j2.get("text") or json.dumps(j2.get("msgs", ""), ensure_ascii=False) or ""), "Antwort nach dem Werkzeug")
C["claude_info_on"] = False
n0 = len(cl.reqs)
ask("Hallo")
b = cl.reqs[n0]["body"] if len(cl.reqs) > n0 else {}
ok(not any(t.get("name") == "knowledge_search" for t in b.get("tools") or []) and "knowledge_search" not in b.get("system", ""), "aus: nicht angeboten, kein Satz")
cl.httpd.shutdown()
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Wissensdatei, Suche, Kapitel, Gespräch mit der Ersatz-Cloud", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp):
    print("B) über HTTP: Schalter unter ⚙️ Werkzeuge", flush=True)
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_info_on", "value": False}, "gast", "gast-pw-123")
        ok(c == 403, "Gast: Schalter gesperrt (%d)" % c)
        for val in (False, True):
            c, r = api("/api/claude/tools", {"action": "set", "key": "claude_info_on", "value": val})
            tl = r.get("tools") or {}
            ok(c == 200 and tl.get("info_on") is val and "ckn_extra" in tl and not any(x.get("key") == "claude_knowledge_on" for x in tl.get("more") or []),
               "Administrator: Schalter %s (%d), ein Schalter" % (val, c))
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = a.datei or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                           key=lambda f: tuple(int(x) for x in re.findall(r"\d+", os.path.basename(f))[:3]))
    datei = os.path.abspath(datei)
    tmp = tempfile.mkdtemp(prefix="mw_ckn_")
    try:
        teil_a(datei, tmp)
        teil_b(datei, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("OK – alles grün" if not FEHLER else "FEHLER (%d):\n  " % len(FEHLER) + "\n  ".join(FEHLER)))
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
