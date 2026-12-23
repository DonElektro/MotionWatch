#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Kopfzeile aufgeräumt, oberer Bereich einklappbar, Profile (Teil 639zzzzk_claude_zzzzzzz_profile) – Ersatz-Cloud.

  A) im eigenen Prozess: drei Profile ab Werk (genauer Regeltext, einmal angelegt, nie überschrieben, gelöscht = bleibt weg), eigenes Profil
     im Rucksack erkannt (Kopf modell / stimme / tempo), Systemtext: Profil zuerst, Regeln direkt in «📏 Regeln» gelten weiter, Profil pro
     Gespräch, neues Gespräch = zuletzt gewähltes, Gesicht-Modus = «Sprechen», Grenze 20 KB (Profil bleibt), Profil weg = nur die Regeln.
  B) über HTTP + Browser 390 px (+ PC): Rechte, Kopfzeile ohne 🙂 / ⛶ (auch im Vollbild), ＋ direkt neben ☰, Bereich ab Werk zu und gemerkt,
     zugeklappt «🧠 Sonnet 5.5» und «💰 %» mit Mini-Balken, Profil-Liste, Profil wechseln → Modell / Stimme / Tempo gesetzt und der
     Systemtext der nächsten Frage enthält die Profilregeln. Bildschirmfotos nach --bilder.

  python3 werkzeuge/claude_profile_test.py [--datei X.py] [--nur a,b] [--bilder ORDNER]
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
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY
EIGEN = "modell: claude-opus-5-5\nstimme: Lautsprecher\ntempo: 1.3\n---\n- Antworte immer mit genau einem Wort: PROFILKURZ.\n"

TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_profile_test as P
T = P.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccpf_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True,
         claude_web_on=False, claude_code_on=False)
for k_ in [k for k in C if k.startswith("claude_") and k.endswith("_on") and k not in ("claude_files_on", "claude_mem_on", "claude_info_on")]:
    C[k_] = False
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["CCPF"]["file"] = os.path.join(os.environ["KI_TMP"], "claude_profil.json")
ns["tausch_rate"] = lambda *a, **k: True
RU, PD = ns["CCM_RULES"], ns["CCPF_DIR"]
def ask(q, cid="", face=None):
    j, e = ns["cc_ask"](cid, q, None, "", "de", False, face=face) if face is not None else ns["cc_ask"](cid, q, None, "", "de", False)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def body(name):
    m = ns["ccf_find"](ns["ccpf_folder"](), name)
    return None if m is None else open(ns["ccf_bin"](ns["_tz_load"](), m), encoding="utf-8").read()
lst = ns["ccpf_list"]()
ok([p["name"] for p in lst] == ["Wie Claude hier", "Unterwegs", "Sprechen"], "drei Profile ab Werk, in dieser Reihenfolge (%s)" % [p["name"] for p in lst])
wch = body("Wie Claude hier.md") or ""
want = ns["CCPF_RULES_ALL"]
ok(wch.endswith("---\n" + want) and "«st» = sofort ein Stand" in wch and "Ampel: 🟢 / 🟡 / 🔴" in wch and "«ss» statt «ß»" in wch, "«Wie Claude hier»: Regeltext genau so")
sp = [p for p in lst if p["name"] == "Sprechen"][0]
ok(sp["tempo"] == 1.15 and sp["voice"] == "phone" and sp["model"] == "" and lst[0]["tempo"] == 1.0 and lst[0]["voice"] == "", "Kopf: Sprechen Tempo 1.15 / Handy, Modell bleibt")
ok("Keine Tabellen" in (body("Sprechen.md") or "") and "höchstens 3" in (body("Sprechen.md") or "") and "Keine Fragebögen" in (body("Unterwegs.md") or ""), "Regeltexte Unterwegs / Sprechen")
# never overwritten, a deleted one does not come back
ns["ccf_write"]("%s/%s/Unterwegs.md" % (RU, PD), "tempo: 1.1\n---\nMEINE Unterwegs-Regel.", overwrite_ok=True, who="admin")
m = ns["ccf_find"](ns["ccpf_folder"](), "Sprechen.md")
ok(ns["tausch_delete"]({"key": "admin", "name": "admin", "admin": True, "is_admin": True, "perms": set(ns["TZ_PERMS"])}, m["id"], "en")[0], "Sprechen gelöscht (Besitzer)")
lst = ns["ccpf_list"]()
ok("MEINE Unterwegs-Regel." in (body("Unterwegs.md") or "") and "Sprechen" not in [p["name"] for p in lst], "geändertes Profil nie überschrieben, gelöschtes kommt nicht wieder")
ns["ccf_write"]("%s/%s/Sprechen.md" % (RU, PD), ns["ccpf_text"]("Standard", "Handy", "1.15", ns["CCPF_RULES_TALK"]), who="admin")
# own profile in the backpack, a rule for all
ok(ns["ccf_write"]("%s/%s/Kurz.md" % (RU, PD), P.EIGEN, who="admin")[0] and ns["ccf_write"](RU + "/alle.md", "REGEL-FUER-ALLE", who="admin")[0], "eigenes Profil + Regel für alle angelegt")
lst = ns["ccpf_list"]()
k = [p for p in lst if p["name"] == "Kurz"]
ok(k and k[0]["model"] == "claude-opus-5-5" and k[0]["voice"] == "pi" and k[0]["tempo"] == 1.3 and "PROFILKURZ" in k[0]["desc"], "eigenes Profil erkannt (%s)" % k)
# system text: the profile of the conversation first, the rules for all too
ok(ns["ccpf_set"]("", "Kurz")[0], "Kurz gewählt (für das nächste neue Gespräch)")
n0 = len(cl.reqs); j, e = ask("Hallo eins"); cid = j["cid"]
s = cl.reqs[n0]["body"]["system"]
ok(ns["cc_load"](cid).get("profile") == "Kurz", "Profil im Gespräch gemerkt")
ok("PROFILKURZ" in s and "REGEL-FUER-ALLE" in s and s.index("PROFILKURZ") < s.index("REGEL-FUER-ALLE") < s.index("<memories>"), "Systemtext: Profil zuerst, dann die Regeln für alle")
ok('name="Profile/Kurz.md"' in s and "DATA written by the user" in s and "Wie Claude hier" not in s and "MEINE Unterwegs" not in s, "als Daten markiert, nur das gewählte Profil")
ok(ns["ccpf_set"](cid, "Unterwegs")[0], "Gespräch auf Unterwegs umgestellt")
n0 = len(cl.reqs); ask("Hallo zwei", cid); s = cl.reqs[n0]["body"]["system"]
ok("MEINE Unterwegs-Regel." in s and "PROFILKURZ" not in s, "nächste Frage: Regeln von Unterwegs")
n0 = len(cl.reqs); j2, e = ask("Hallo neu"); s = cl.reqs[n0]["body"]["system"]
ok(j2["cid"] != cid and ns["cc_load"](j2["cid"]).get("profile") == "Unterwegs" and "MEINE Unterwegs-Regel." in s, "neues Gespräch nimmt das zuletzt gewählte")
n0 = len(cl.reqs); j3, e = ask("Hallo Gesicht", face=True); s = cl.reqs[n0]["body"]["system"]
ok(ns["cc_load"](j3["cid"]).get("profile") == "Sprechen" and "höchstens 3" in s, "Gesicht-Modus: neues Gespräch mit «Sprechen»")
ok(ns["ccpf_set"]("", "Gibt-es-nicht")[0] is False and ns["ccpf_set"](cid, "")[0], "unbekanntes Profil abgelehnt, «Ohne Profil» geht")
n0 = len(cl.reqs); ask("Hallo ohne", cid); s = cl.reqs[n0]["body"]["system"]
ok("MEINE Unterwegs" not in s and "REGEL-FUER-ALLE" in s, "ohne Profil: nur die Regeln für alle")
# limit 20 KB: the profile stays, the oldest go
ns["ccpf_set"](cid, "Kurz")
for k_ in range(3):
    ns["ccf_write"](ns["CCM_MEMS"] + "/gross%d.md" % k_, ("Notiz %d " % k_) + "x" * 7600, who="admin")
    ns["ccf_find"](ns["ccf_folder"]([ns["CCM_MEMS"]]), "gross%d.md" % k_)["t"] = 1000000 + k_
n0 = len(cl.reqs); j, e = ask("Hallo gross", cid); s = cl.reqs[n0]["body"]["system"]
ok("PROFILKURZ" in s and "Notiz 0 " not in s and "Notiz 2 " in s and len(s.encode()) < 26000, "über 20 KB: Profil bleibt, das Älteste fällt weg")
# the profile file gone: only the rules
mk = ns["ccf_find"](ns["ccpf_folder"](), "Kurz.md")
ns["tausch_delete"]({"key": "admin", "name": "admin", "admin": True, "is_admin": True, "perms": set(ns["TZ_PERMS"])}, mk["id"], "en")
n0 = len(cl.reqs); ask("Hallo weg", cid); s = cl.reqs[n0]["body"]["system"]
ok("PROFILKURZ" not in s and "REGEL-FUER-ALLE" in s, "Profil gelöscht: nur noch die Regeln")
# Claude cannot write profiles
r = ns["ccf_run_tool"]({"cid": cid, "acts": [], "lang": "de"}, "backpack_write", {"path": "📏 Regeln/Profile/x.md", "content": "frech"}, "anthropic")
ok(ns["ccf_find"](ns["ccpf_folder"](), "x.md") is None, "Claude schreibt nichts nach «📏 Regeln/Profile» (%s)" % str(r)[:80])
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Profile ab Werk, eigenes Profil, Systemtext, pro Gespräch, Grenze", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


JS_TOP = """() => { const v = e => !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0;
  const top = document.querySelector('.cc-top'), btns = [...top.querySelectorAll('button')].filter(v);
  const l = document.getElementById('cc-list-btn'), n = document.getElementById('cc-new'), h = document.getElementById('cc-title');
  return {txt: btns.map(b => b.textContent.trim()), face: !!top.querySelector('#cc-face-btn'), full: !!top.querySelector('#cc-full'),
    newNext: top.firstElementChild === l && document.getElementById('cc-sum').contains(h) && document.getElementById('cc-sum').nextElementSibling === n, nx: n.getBoundingClientRect().left, hx: h.getBoundingClientRect().left,
    lx: v(l) ? l.getBoundingClientRect().right : 0, tools: v(document.querySelector('.cc-tools')), tl: v(document.getElementById('cc-tl')),
    sum: v(document.getElementById('cc-sum')), m: document.getElementById('cc-sum-m').textContent, k: document.getElementById('cc-sum-k').textContent,
    kv: v(document.getElementById('cc-sum-k')), kcls: document.getElementById('cc-sum-k').className, bar: (document.querySelector('#cc-sum-k .ck-mb b') || {style: {}}).style.width,
    prof: document.getElementById('cc-prof-n').textContent, rowIn: [...document.querySelectorAll('#cc-row button')].filter(v).map(b => b.textContent.trim()),
    sw: document.documentElement.scrollWidth, full_on: document.documentElement.classList.contains('cc-full')}; }"""


def wait_job(api, cid):
    t0 = time.time()
    while time.time() - t0 < 60:
        c, r = api("/api/claude/conv", {"action": "get", "id": cid})
        if c == 200 and not r["conv"]["job"]:
            return r["conv"]
        time.sleep(0.3)
    return None


def teil_b(datei, tmp, bilder):
    print("B) über HTTP + Browser 390 px / PC", flush=True)
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "claude_web_on": False, "claude_code_on": False, "cloud_budget_usd": 4.0}
    _pop = K.subprocess.Popen                                  # without «--demo»: the owner writes his profile into the backpack (/api/tausch)
    K.subprocess.Popen = lambda args, *a, **k: _pop([x for x in args if x != "--demo"], *a, **k)
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        K.subprocess.Popen = _pop
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        api("/api/cloud/kosten", {"action": "set", "budget": 4.0})
        c, r = api("/api/claude/profile", None, "gast", "gast-pw-123")
        ok(c == 403, "Gast: Profile gesperrt (%d)" % c)
        c, r = api("/api/claude/profile")
        ok(c == 200 and [x["name"] for x in r["profiles"]["list"]] == ["Wie Claude hier", "Unterwegs", "Sprechen"] and r["profiles"]["last"] == "Wie Claude hier"
           and r["profiles"]["last_face"] == "Sprechen", "Administrator: drei Profile ab Werk (%s)" % (r.get("profiles") or {}).get("list"))
        c, r = api("/api/claude/profile", {"action": "set", "name": "Gibt-es-nicht"})
        ok(c == 400, "unbekanntes Profil abgelehnt (%d)" % c)
        # the own profile: the owner writes «Kurz.md» into «🤖 Claude › 📏 Regeln › Profile» (backpack, action newtext)
        c, r = api("/api/tausch", {"action": "newtext", "name": "Kurz.md", "area": "all", "folder": "🤖 Claude › 📏 Regeln › Profile", "text": EIGEN, "lang": "de"})
        ok(c == 200, "eigenes Profil im Rucksack angelegt (%d %s)" % (c, r.get("error")))
        c, r = api("/api/claude/profile")
        k = [x for x in (r.get("profiles") or {}).get("list") or [] if x["name"] == "Kurz"]
        ok(k and k[0]["model"] == "claude-opus-5-5" and k[0]["voice"] == "pi" and k[0]["tempo"] == 1.3, "eigenes Profil erkannt (%s)" % k)
        from playwright.sync_api import sync_playwright
        os.makedirs(bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                api("/api/ui", {"set": {"mw-cc-cur": ""}})            # mw-* keys follow the user through /api/ui: start with a new conversation
                ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                     http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                ctx.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\",\"settings\",\"rec\",\"history\","
                                    "\"sim\",\"protect\",\"zones\",\"cams\",\"place\",\"tools\"]');localStorage.removeItem('mw-cc-cur')}catch(e){}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(base + "/claude", wait_until="domcontentloaded")
                pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an') && /Sonnet/.test(document.getElementById('cc-sum-m').textContent)"
                                     " && /%/.test(document.getElementById('cc-sum-k').textContent)", timeout=30000)
                K.weg(pg)
                x = pg.evaluate(JS_TOP)
                ok(not x["face"] and not x["full"] and "🙂" not in x["txt"] and "⛶" not in x["txt"], "%s: Kopfzeile ohne 🙂 und ⛶ (%s)" % (name, x["txt"]))
                ok(x["newNext"] and x["nx"] > x["hx"] >= x["lx"], "%s: Kopf ☰, Titel mit Modell und Profil, neues Gespräch" % name)
                ok("⛶" in x["rowIn"] and "👁" in x["rowIn"], "%s: über dem Text in der Knopfreihe %s" % (name, x["rowIn"]))
                ok(not x["tools"] and not x["tl"] and x["sum"], "%s: oberer Bereich ab Werk zu" % name)
                ok(x["m"].startswith("Sonnet 5.5 · ") and x["kv"] and "💰" in x["k"] and "100" in x["k"] and "ck-g" in x["kcls"] and x["bar"] == "100%",
                   "%s: zugeklappt «%s» und «%s» (%s, Balken %s; %s)" % (name, x["m"], x["k"], x["kcls"], x["bar"],
                   pg.evaluate("() => [localStorage.getItem('mw-cc-cur'), localStorage.getItem('mw-cc-model'), document.getElementById('cc-model').value, document.getElementById('cc-title').textContent]")))
                want = "Wie Claude hier" if name == "handy" else "Sprechen"          # the PC: the last one chosen on the phone
                ok(x["prof"] == want and x["m"].endswith(want), "%s: Profil oben «%s» (zuletzt gewählt: %s)" % (name, x["prof"], want))
                ok(x["sw"] <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, x["sw"]))
                pg.screenshot(path=os.path.join(bilder, "profil_%s_zu.png" % name))
                pg.locator("#cc-sum").click(); pg.wait_for_timeout(1200)          # mw-* keys go to /api/ui after 0.7 s (ui_seed_script, 470)
                x = pg.evaluate(JS_TOP)
                ok(x["tools"] and x["tl"] and pg.locator("#cc-sum").get_attribute("aria-expanded") == "true", "%s: Antippen klappt auf" % name)
                pg.screenshot(path=os.path.join(bilder, "profil_%s_auf.png" % name))
                pg.reload(wait_until="domcontentloaded"); pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
                K.weg(pg)
                ok(pg.evaluate(JS_TOP)["tools"], "%s: offen gemerkt (nach dem Neuladen) %s" % (name, pg.evaluate("() => [localStorage.getItem('mw-cc-top-open'), document.documentElement.className]")))
                pg.locator("#cc-sum").click(); pg.wait_for_timeout(1200)
                pg.reload(wait_until="domcontentloaded"); pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
                K.weg(pg)
                ok(not pg.evaluate(JS_TOP)["tools"], "%s: zu gemerkt (%s)" % (name, pg.evaluate("() => [localStorage.getItem('mw-cc-top-open'), document.documentElement.className]")))
                pg.locator("#cc-sum").click()                                       # the profile is a row of the settings (owner 23.12.2026)
                pg.locator("#cc-prof-btn").click(); pg.wait_for_timeout(300)
                items = pg.evaluate("() => [...document.querySelectorAll('#cc-plist .cc-pi')].map(b => [b.dataset.name, b.getAttribute('aria-checked'), b.textContent])")
                ok([i[0] for i in items] == ["Wie Claude hier", "Unterwegs", "Sprechen", "Kurz", ""] and [i[0] for i in items if i[1] == "true"] == [want], "%s: Profil-Liste %s" % (name, [i[0] for i in items]))
                ok(any("Tempo 1.15" in i[2] for i in items), "%s: Sprechen zeigt Tempo 1.15 (%s)" % (name, [i[2][:60] for i in items]))
                pg.screenshot(path=os.path.join(bilder, "profil_%s_liste.png" % name))
                pg.locator('#cc-plist .cc-pi[data-name="Sprechen"]').click()
                pg.wait_for_function("() => document.getElementById('cc-prof-n').textContent.includes('Sprechen') && document.getElementById('cc-plist').hidden", timeout=10000)
                st = pg.evaluate("() => [document.getElementById('cc-read').value, window.MWCC.prof().rate, window.MWVoice.rate]")
                ok(st[0] == "phone" and st[1] == 1.15, "%s: Sprechen → Vorlesen Handy, Tempo 1.15 (%s)" % (name, st))
                # send: the next question has the rules of «Sprechen»
                n0 = len(cl.reqs)
                pg.fill("#cc-q", "Hallo Profil " + name); pg.locator("#cc-go").click()
                t0 = time.time()
                while time.time() - t0 < 30 and len(cl.reqs) <= n0:
                    time.sleep(0.2)
                s = cl.reqs[n0]["body"]["system"] if len(cl.reqs) > n0 else ""
                ok("höchstens 3 Sätze" in s and 'name="Profile/Sprechen.md"' in s, "%s: Systemtext enthält die Profilregeln" % name)
                pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=30000)
                c, r = api("/api/claude/state")
                cid = r["state"]["convs"][0]["id"]
                conv = api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"]
                ok(conv.get("profile") == "Sprechen", "%s: Profil im Gespräch gemerkt" % name)
                # own profile: model + voice + speed set
                pg.locator("#cc-prof-btn").click(); pg.wait_for_timeout(300)
                pg.locator('#cc-plist .cc-pi[data-name="Kurz"]').click()
                pg.wait_for_function("() => document.getElementById('cc-prof-n').textContent.includes('Kurz')", timeout=10000)
                st = pg.evaluate("() => [document.getElementById('cc-model').value, document.getElementById('cc-read').value, window.MWVoice.rate, document.getElementById('cc-sum-m').textContent]")
                ok(st[0] == "claude-opus-5-5" and st[1] == "pi" and st[2] == 1.3 and st[3] == "Opus 5.5 · Kurz", "%s: Kurz → Modell, Stimme, Tempo gesetzt (%s)" % (name, st))
                t0 = time.time()
                while time.time() - t0 < 10 and api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"].get("model") != "claude-opus-5-5":
                    time.sleep(0.3)
                conv = api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"]
                ok(conv.get("profile") == "Kurz" and conv.get("model") == "claude-opus-5-5", "%s: Gespräch: Profil und Modell gemerkt (%s, %s)" % (name, conv.get("profile"), conv.get("model")))
                n0 = len(cl.reqs)
                pg.fill("#cc-q", "Hallo Kurz " + name); pg.locator("#cc-go").click()
                t0 = time.time()
                while time.time() - t0 < 30 and len(cl.reqs) <= n0:
                    time.sleep(0.2)
                b_ = cl.reqs[n0]["body"] if len(cl.reqs) > n0 else {}
                ok("PROFILKURZ" in b_.get("system", "") and "höchstens 3 Sätze" not in b_.get("system", "") and b_.get("model") == "claude-opus-5-5",
                   "%s: nach dem Wechsel: Profilregeln von Kurz und sein Modell in der Anfrage" % name)
                pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=30000)
                pg.evaluate("() => { const r = document.getElementById('cc-read'); r.value = 'off'; r.dispatchEvent(new Event('change')); }")
                pg.locator("#cc-prof-btn").click(); pg.wait_for_timeout(200)
                pg.locator('#cc-plist .cc-pi[data-name="Sprechen"]').click()
                pg.wait_for_function("() => document.getElementById('cc-prof-n').textContent.includes('Sprechen')", timeout=10000)
                pg.evaluate("() => document.getElementById('cc-new').click()")
                pg.wait_for_function("() => document.getElementById('cc-prof-n').textContent.includes('Sprechen')", timeout=10000)
                ok(True, "%s: neues Gespräch nimmt das zuletzt gewählte (Sprechen)" % name)
                # full screen: no 🙂 / ⛶ above either
                pg.evaluate("() => window.scrollTo(0, 0)"); pg.locator("#cc-sum").click(); pg.wait_for_timeout(1200)      # settings closed again
                pg.locator("#cc-full-in").click(); pg.wait_for_function("() => document.documentElement.classList.contains('cc-full')", timeout=5000)
                x = pg.evaluate(JS_TOP)
                ok(x["full_on"] and "🙂" not in x["txt"] and "⛶" not in x["txt"] and "×" in x["txt"] and x["sum"] and not x["tools"],
                   "%s: Vollbild: oben %s, Bereich zu (%s), Zeile sichtbar (%s)" % (name, x["txt"], x["tools"], x["sum"]))
                pg.screenshot(path=os.path.join(bilder, "profil_%s_vollbild.png" % name))
                pg.locator("#cc-full-x").click(); pg.wait_for_timeout(300)
                ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_profile_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Profile und Kopfzeile · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccpf_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Profile und Kopfzeile: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
