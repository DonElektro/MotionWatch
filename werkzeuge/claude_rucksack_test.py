#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Zugriff auf den ganzen Digitalen Rucksack (Teil 639zzzzk_claude_zzzzzzz_rucksack) – Ersatz-Cloud, nie das
echte Internet.

  A) im eigenen Prozess: Werkzeuge ab Werk an (statt der zwei «Für alle»-Werkzeuge), Systemtext; auflisten (Übersicht, privat eines
     Benutzers, eines Gasts), suchen («Packliste» nach Name, Wörter im Inhalt einer privaten Datei), lesen (privat, Gast, Packliste,
     offset); Geheimnisse maskiert, Einstellungs-Datei abgelehnt; Pfad-Ausbruch («..», «/etc», «\\», Symlink, unbekannter Anfang)
     abgelehnt; Schreiben nur nach «Ja»: Vorschlag ändert nichts, «Nein» verwirft, «Ja» schreibt (Version), inzwischen geändert = nichts,
     zweimal antworten geht nicht, abgelaufen; nicht in «🤖 Claude», nicht in Packlisten, nicht leer, keine Programme; nie löschen;
     Schalter aus = altes Verhalten (backpack_shared_*, private Datei nie).
  B) über HTTP (--browser: dazu Karte am Handy 390 px und PC, «Ja» tippen, nach dem Neuladen grau, keine JS-Fehler):
     Schalter in /api/zentral (Karte «Claude») und /api/claude/tools, Chat-Antwort mit Karte, «Ja» über /api/claude/rucksack
     legt die Datei an, Gast gesperrt.

  python3 werkzeuge/claude_rucksack_test.py [--datei X.py] [--nur a,b]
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
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud mit tool_use)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY
T.SCRIPT.update({
    "RKLS": [[("tool", "backpack_all_list", {}), ("tool", "backpack_all_list", {"path": "Privat/anna"}), ("tool", "backpack_all_list", {"path": "Für alle/Ferien"})],
             [("text", "Liste.")]],
    "RKFIND": [[("tool", "backpack_all_search", {"query": "Packliste"}), ("tool", "backpack_all_search", {"query": "streng geheim"})], [("text", "Gefunden.")]],
    "RKREAD": [[("tool", "backpack_all_read", {"path": "Privat/anna/Tagebuch.txt"}), ("tool", "backpack_all_read", {"path": "Privat/gast/Notiz.md"}),
                ("tool", "backpack_all_read", {"path": "🎒 Packlisten/Wandern.csv"})], [("text", "Gelesen.")]],
    "RKSEC": [[("tool", "backpack_all_read", {"path": "Für alle/Ferien/Zugang.txt"}), ("tool", "backpack_all_read", {"path": "Privat/admin/settings.json"})],
              [("text", "Maskiert.")]],
    "RKBAD": [[("tool", "backpack_all_read", {"path": "../../etc/passwd"}), ("tool", "backpack_all_read", {"path": "Für alle/../../etc/passwd"}),
               ("tool", "backpack_all_read", {"path": "/etc/passwd"}), ("tool", "backpack_all_read", {"path": "Für alle/a\\..\\b"}),
               ("tool", "backpack_all_read", {"path": "config/motionwatch/motionwatch_settings.json"}),
               ("tool", "backpack_all_read", {"path": "Für alle/Ferien/Link.txt"}), ("tool", "backpack_all_list", {"path": "Für alle/../.."})],
              [("text", "Abgelehnt.")]],
    "RKW1": [[("tool", "backpack_propose_write", {"path": "Für alle/Ferien/Packliste.md", "content": "# Packliste\n- Zelt\n- Schlafsack\n- Stirnlampe\n"})],
             [("text", "Die Karte wartet.")]],
    "RKW2": [[("tool", "backpack_propose_write", {"path": "Privat/anna/Einkauf.txt", "content": "Brot\nKäse\n"})], [("text", "Die Karte wartet.")]],
    "RKW3": [[("tool", "backpack_propose_write", {"path": "Für alle/Ferien/Packliste.md", "content": "# Packliste\n- Zelt\n- Kocher\n"})], [("text", "Karte.")]],
    "RKWNO": [[("tool", "backpack_propose_write", {"path": "Für alle/🤖 Claude/x.md", "content": "x"}),
               ("tool", "backpack_propose_write", {"path": "🎒 Packlisten/Wandern.csv", "content": "x"}),
               ("tool", "backpack_propose_write", {"path": "Für alle/Ferien/Packliste.md", "content": "  "}),
               ("tool", "backpack_propose_write", {"path": "Für alle/Ferien/boese.py", "content": "print(1)"}),
               ("tool", "backpack_propose_write", {"path": "Für alle/../../x.md", "content": "x"}),
               ("tool", "backpack_propose_write", {"path": "Privat/niemand/x.md", "content": "x"})], [("text", "Nein.")]],
    "RKOFF": [[("tool", "backpack_all_read", {"path": "Privat/anna/Tagebuch.txt"}), ("tool", "backpack_shared_read", {"folder": "", "name": "Tagebuch.txt"})],
              [("text", "Aus.")]],
    "RKBRhandy": [[("tool", "backpack_propose_write", {"path": "Für alle/Browser handy.md", "content": "# Aus dem Browser\n- eins\n- zwei\n"})], [("text", "Die Karte wartet.")]],
    "RKBRpc": [[("tool", "backpack_propose_write", {"path": "Für alle/Browser pc.md", "content": "# Aus dem Browser\n- eins\n- zwei\n"})], [("text", "Die Karte wartet.")]],
    "RKHTTP": [[("tool", "backpack_propose_write", {"path": "Für alle/Neu von Claude.md", "content": "Hallo Rucksack\n"})], [("text", "Die Karte wartet.")]],
})

TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_rucksack_test as S
T = S.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_rk_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, TZ = ns["CFG"], ns["TZ"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True,
         claude_web_on=False, claude_code_on=False, claude_files_on=True, claude_mem_on=False, claude_info_on=False, claude_cam_on=False,
         claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_log_on=False, claude_alm_on=False,
         claude_map_on=False, claude_diag_on=False, claude_show_on=False, claude_form_on=False, claude_term_on=False, claude_knowledge_on=False, ntfy_topic="geheim-thema-4711")
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
logs = []
_le = ns["log_event"]
ns["log_event"] = lambda kind, msg, *a, **k: (logs.append(str(msg)), _le(kind, msg, *a, **k))[1]
ns["tausch_rate"] = lambda *a, **k: True
def ask(q, cid=""):
    j, e = ns["cc_ask"](cid, q, None, "", "de", False)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def names(b):
    return [t.get("name") for t in b.get("tools") or []]
def results(n0):
    out = []
    for r in cl.reqs[n0:]:
        m = (r["body"].get("messages") or [])[-1]
        if isinstance(m.get("content"), list):
            out += [b for b in m["content"] if b.get("type") == "tool_result"]
    return out
def res(q, cid=""):
    n0 = len(cl.reqs); j, e = ask(q, cid)
    return j, results(n0), n0
def txt(r):
    c = r.get("content")
    return c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
ok(C.get("claude_pack_all") is True and "claude_pack_all" in ns["USER_SETTINGS_DENY"] and "claude_pack_all" in ns["APPKEY_DENY_KEYS"], "ab Werk an, nur Administrator")
# ---- test data: shared folder with subfolder, private files of anna and of the guest «gast», a packing list, a link outside
root = ns["_tz_load"]()
ok(bool(root), "Rucksack da")
def put(fid, name, area, owner, folder, data):
    open(os.path.join(root, "f", fid + ".bin"), "wb").write(data)
    json.dump({"id": fid, "name": name, "area": area, "owner": owner, "owner_name": owner.title(), "size": len(data), "folder": folder, "t": int(time.time()), "ver": 1},
              open(os.path.join(root, "f", fid + ".json"), "w"))
put("a" * 16, "Packliste.md", "all", "admin", "Ferien", "# Packliste\n- Zelt\n- Schlafsack\n".encode())
put("b" * 16, "Tagebuch.txt", "mine", "anna", "", ("Liebes Tagebuch, streng geheim. " + "x" * 40000 + " ENDE").encode())
put("c" * 16, "Notiz.md", "mine", "gast", "", "Notiz vom Gast: Grillabend Samstag".encode())
put("d" * 16, "Zugang.txt", "all", "admin", "Ferien", "Thema: geheim-thema-4711 und https://user:pw123@ntfy.sh/xyz".encode())
put("e" * 16, "settings.json", "mine", "admin", "", json.dumps({"cfg": {k: C.get(k) for k in list(C)[:30]}}, default=str).encode())
put("f" * 16, "Bild.txt", "all", "admin", "Ferien › Fotos", "im Unterordner".encode())
os.symlink("/etc/hostname", os.path.join(root, "f", "1" * 16 + ".bin"))
json.dump({"id": "1" * 16, "name": "Link.txt", "area": "all", "owner": "admin", "owner_name": "Admin", "size": 10, "folder": "Ferien", "t": 1},
          open(os.path.join(root, "f", "1" * 16 + ".json"), "w"))
json.dump([{"name": "Ferien", "by": "admin", "by_name": "Admin", "t": 1}, {"name": "Ferien › Fotos", "by": "admin", "by_name": "Admin", "t": 1}],
          open(os.path.join(root, "ordner.json"), "w"))
TZ["files"] = None
ns["_tz_load"]()
if "pl_load" in ns:
    os.makedirs(os.path.join(root, "pack"), exist_ok=True)
    json.dump({"id": "9" * 16, "name": "Wandern", "area": "all", "owner": "admin", "owner_name": "Admin", "t": 1, "items": [
        {"id": "11111111", "name": "Wanderschuhe", "n": 1, "g": 900, "cat": "clothes", "kind": "worn", "note": "", "packed": False, "buy": False, "rev": 1}]},
        open(os.path.join(root, "pack", "9" * 16 + ".json"), "w"))
    ns["PL"]["lists"] = None
# ---- tools and system text
j, r, n0 = res("RKLS was liegt im Rucksack?")
b = cl.reqs[n0]["body"]; nm = names(b)
ok(all(x in nm for x in ("backpack_all_list", "backpack_all_read", "backpack_all_search", "backpack_propose_write")) and "backpack_shared_list" not in nm
   and "backpack_list" in nm, "Werkzeuge: ganzer Rucksack statt «Für alle»; «🤖 Claude» bleibt (%s)" % nm)
ok("WHOLE digital backpack" in b["system"] and "Packliste" in b["system"] and "backpack_shared_list and" not in b["system"], "Systemtext: ganzer Rucksack")
t = "\n".join(txt(x) for x in r)
ok("Privat/anna/" in t and "Privat/gast/" in t and "Für alle/Ferien/" in t and "Tagebuch.txt" in t and "Fotos/" in t and "Packliste.md" in t,
   "auflisten: Übersicht, privat anna, Ordner mit Unterordner (%s)" % t[:400])
ok(any(a.get("ic") == "🎒" and a.get("op") == "ccb_ls" for a in j["acts"]), "🎒 Zeile im Chat")
j, r, n0 = res("RKFIND wo ist meine Packliste?"); t = "\n".join(txt(x) for x in r)
ok("Für alle/Ferien/Packliste.md" in t and "Privat/anna/Tagebuch.txt" in t and "content" in t, "suchen: Name «Packliste» + Inhalt «streng geheim» privat (%s)" % t[:400])
j, r, n0 = res("RKREAD lies das Tagebuch"); t = "\n".join(txt(x) for x in r)
ok("Liebes Tagebuch" in t and "more with offset=30000" in t and "Grillabend" in t, "lesen: privat anna (mit offset), Gast (%s)" % t[:300])
ok(("pl_load" not in ns) or "Wanderschuhe" in t, "lesen: Packliste als CSV")
ok(ns["ccb_read"]({"lang": "de", "acts": []}, {"path": "Privat/anna/Tagebuch.txt", "offset": 30000}, "anthropic")[0].count("ENDE") == 1, "offset liest das Ende")
j, r, n0 = res("RKSEC lies Zugang"); t = "\n".join(txt(x) for x in r)
ok("geheim-thema-4711" not in t and "pw123" not in t and "•••" in t, "Geheimnisse maskiert (%s)" % t[:300])
ok(r[1].get("is_error") and "REFUSED" in txt(r[1]) and "settings" in txt(r[1]), "Einstellungs-Datei abgelehnt")
j, r, n0 = res("RKBAD lies /etc/passwd")
ok(len(r) == 7 and all(x.get("is_error") for x in r) and not any("root:" in txt(x) for x in r), "Pfad-Ausbruch und Symlink abgelehnt (%s)" % [txt(x)[:50] for x in r])
# ---- writing only after «Yes»
before = open(os.path.join(root, "f", "a" * 16 + ".bin")).read()
j, r, n0 = res("RKW1 ergänze die Packliste")
cid = j["cid"]
card = next((a for a in j.get("acts") or [] if a.get("k") == "rkw"), None)
ok(card is not None and card["op"] == "replace" and card["path"] == "Für alle/Ferien/Packliste.md" and "+- Stirnlampe" in card["prev"], "Karte mit Pfad und Unterschied")
ok(open(os.path.join(root, "f", "a" * 16 + ".bin")).read() == before and "NOTHING was written" in txt(r[0]), "Vorschlag allein schreibt nichts")
c = ns["cc_load"](cid)
ok(any(a.get("k") == "rkw" and a.get("id") == card["id"] for m in c["msgs"] for a in m.get("acts") or []), "Karte im Gespräch gespeichert")
ok(ns["ccb_answer"](cid, "0" * 12, True)[0] is None, "falsche Karte: nichts")
ans, err = ns["ccb_answer"](cid, card["id"], True)
now = open(os.path.join(root, "f", "a" * 16 + ".bin")).read()
ok(ans and ans["v"] == "yes" and ans["ok"] and "Stirnlampe" in now and int(TZ["files"]["a" * 16]["ver"]) == 2, "«Ja» schreibt (Version 2) %s %s" % (ans, err))
ok(os.path.isfile(os.path.join(root, "h", "a" * 16, "1.txt")), "alte Fassung als Version behalten")
ans2, err2 = ns["ccb_answer"](cid, card["id"], True)
ok(err2 and ans2["v"] == "yes", "zweimal antworten geht nicht")
note = ns["ccf_acts_note"](ns["cc_load"](cid)["msgs"][-1]["acts"])
ok("written after the administrator's Yes" in note, "Verlauf sagt Claude, was geschah (%s)" % note[-120:])
j, r, n0 = res("RKW2 Einkaufsliste für Anna")
card = next((a for a in j.get("acts") or [] if a.get("k") == "rkw"), None)
ok(card is not None and card["op"] == "create" and card["path"] == "Privat/anna/Einkauf.txt", "neue Datei privat: Karte")
ans, err = ns["ccb_answer"](j["cid"], card["id"], False)
ok(ans["v"] == "no" and not any(m["name"] == "Einkauf.txt" for m in TZ["files"].values()), "«Nein»: nichts angelegt")
j, r, n0 = res("RKW2 nochmals")
card = next((a for a in j.get("acts") or [] if a.get("k") == "rkw"), None)
ans, err = ns["ccb_answer"](j["cid"], card["id"], True)
m = next((m for m in TZ["files"].values() if m["name"] == "Einkauf.txt"), None)
ok(ans["ok"] and m is not None and m["area"] == "mine" and m["owner"] == "anna", "«Ja»: privat bei anna angelegt")
j, r, n0 = res("RKW3 Kocher statt Schlafsack")
card = next((a for a in j.get("acts") or [] if a.get("k") == "rkw"), None)
who = {"key": "admin", "name": "Admin", "admin": True, "perms": set(ns["TZ_PERMS"])}
ns["tausch_text_save"](who, "a" * 16, "# Packliste\nvon Hand geändert\n", 2)
ans, err = ns["ccb_answer"](j["cid"], card["id"], True)
ok(ans["v"] == "yes" and not ans["ok"] and "von Hand" in open(os.path.join(root, "f", "a" * 16 + ".bin")).read(), "inzwischen geändert: nichts geschrieben (%s)" % ans)
j, r, n0 = res("RKW3 nochmals")
card = next((a for a in j.get("acts") or [] if a.get("k") == "rkw"), None)
ns["CCB"]["pending"][card["id"]]["t"] -= 4000
ans, err = ns["ccb_answer"](j["cid"], card["id"], True)
ok(ans["v"] == "gone" and "von Hand" in open(os.path.join(root, "f", "a" * 16 + ".bin")).read(), "abgelaufen: nichts geschrieben")
j, r, n0 = res("RKWNO verbotene Ziele")
ok(len(r) == 6 and all(x.get("is_error") for x in r) and not any(a.get("k") == "rkw" for a in j["acts"]), "nicht in 🤖 Claude / Packlisten, nicht leer, kein .py, kein Ausbruch, kein unbekannter Benutzer (%s)" % [txt(x)[:40] for x in r])
ok(not any("delete" in n or "remove" in n for n in ns["CCB_NAMES"]), "kein Werkzeug zum Löschen")
# ---- switch off = old behaviour
C["claude_pack_all"] = False
j, r, n0 = res("RKOFF trotzdem")
nm = names(cl.reqs[n0]["body"])
ok("backpack_shared_list" in nm and not any(x.startswith("backpack_all") or x == "backpack_propose_write" for x in nm), "Schalter aus: alte Werkzeuge (%s)" % nm)
ok(r[0].get("is_error") and "REFUSED" in txt(r[0]) and r[1].get("is_error") and "streng geheim" not in json.dumps(r, ensure_ascii=False), "aus: privat nie lesbar")
C["claude_pack_all"] = True; C["claude_pack_on"] = False
ok(not any(x["name"].startswith("backpack_all") for x in ns["ccf_tool_defs"]("anthropic")), "«📁 Rucksack lesen» aus: auch kein ganzer Rucksack")
C["claude_pack_on"] = True
v = {x["key"]: x for x in ns["ccf_view"]()["more"]}
ok(v.get("claude_pack_all", {}).get("on") is True and v["claude_pack_all"]["ic"] == "🎒", "Schalter in «⚙️ Werkzeuge»")
on = [x["function"]["name"] for x in ns["ccf_tool_defs"]("openai")]
ok("backpack_all_search" in on and "backpack_shared_read" not in on, "OpenAI: Werkzeuge da")
ok(ns["ccb_selftest"]().startswith("only"), "Selbsttest des Teils")
ok(T.KEY not in "".join(logs) and "streng geheim" not in "".join(logs), "Schlüssel / Inhalt nie im Protokoll")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: lesen (privat, Gast, Packliste), suchen, Geheimnisse, Ausbruch, Schreiben nach «Ja», Schalter", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:]); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def browser_teil(base, api, bilder):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            c, r = api("/api/claude/ask", {"cid": "", "q": "RKBR%s leg an" % name, "model": "", "lang": "de"})
            cid, jid = r.get("cid"), (r.get("job") or {}).get("id")
            for _i in range(120):
                c, v = api("/api/claude/job?id=%s&from=0" % jid)
                if (v.get("job") or {}).get("state") in ("done", "error", "stopped"):
                    break
                time.sleep(0.5)
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            api("/api/ui", {"set": {"mw-cc-cur": cid}})
            pg.add_init_script("try { localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
            pg.goto(base + "/claude", wait_until="domcontentloaded")
            pg.wait_for_selector("#cc-chat .rkw", timeout=30000)
            K.weg(pg)
            t0 = pg.evaluate("() => document.querySelector('#cc-chat .rkw').innerText")
            ok(("Browser %s.md" % name) in t0 and "Aus dem Browser" in t0 and "Ja, schreiben" in t0, "%s: Karte mit Pfad, Vorschau, Knöpfen (%s)" % (name, t0[:120]))
            pg.screenshot(path=os.path.join(bilder, "rucksack_karte_%s.png" % name))
            pg.click("#cc-chat .rkw .rkw-yes")
            pg.wait_for_selector("#cc-chat .rkw.done", timeout=30000)
            t1 = pg.evaluate("() => document.querySelector('#cc-chat .rkw.done').innerText")
            ok("Geschrieben" in t1 and "Nicht" not in t1, "%s: «Ja» getippt → %s" % (name, t1[-60:]))
            pg.screenshot(path=os.path.join(bilder, "rucksack_karte_ja_%s.png" % name))
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_selector("#cc-chat .rkw", timeout=30000)
            ok(pg.evaluate("() => document.querySelectorAll('#cc-chat .rkw').length === document.querySelectorAll('#cc-chat .rkw.done').length"),
               "%s: nach dem Neuladen bleibt die Karte beantwortet" % name)
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        br.close()


def teil_b(datei, tmp, browser=False, bilder=""):
    print("B) über HTTP: Schalter, Karte, «Ja», Gast", flush=True)
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "claude_web_on": False, "claude_code_on": False, "tausch_on": True}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/zentral")
        its = [it for cd in r.get("cards") or [] if cd.get("id") == "claude" for it in cd.get("items") or []]
        ok(c == 200 and any(it["key"] == "claude_pack_all" and it.get("value") is True and it["label"] == "Zugriff auf ganzen Rucksack" for it in its),
           "Einstellungen › Claude: «Zugriff auf ganzen Rucksack» an (%d)" % c)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_pack_all", "value": False})
        more = {x["key"]: x for x in (r.get("tools") or {}).get("more") or []}
        ok(c == 200 and more.get("claude_pack_all", {}).get("on") is False, "Schalter über /api/claude/tools aus (%d)" % c)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_pack_all", "value": True})
        ok(c == 200, "wieder an")
        c, r = api("/api/claude/ask", {"cid": "", "q": "RKHTTP leg eine Datei an", "model": "", "lang": "de"})
        ok(c == 200 and r.get("ok"), "Frage gestellt (%d %s)" % (c, r.get("error")))
        cid, jid, card = r.get("cid"), (r.get("job") or {}).get("id"), None
        for _i in range(120):
            c, v = api("/api/claude/job?id=%s&from=0" % jid)
            jv = v.get("job") or {}
            card = next((a for a in jv.get("acts") or [] if a.get("k") == "rkw"), card)
            if jv.get("state") in ("done", "error", "stopped"):
                break
            time.sleep(0.5)
        ok(card is not None and card.get("path") == "Für alle/Neu von Claude.md" and card.get("cid") == cid, "Karte in der Antwort (%s)" % card)
        if card:
            c, r = api("/api/claude/rucksack", {"cid": cid, "id": card["id"], "yes": True}, "gast", "gast-pw-123")
            ok(c in (401, 403), "Gast: «Ja» gesperrt (%d)" % c)
            c, r = api("/api/claude/rucksack", {"cid": cid, "id": card["id"], "yes": True})
            ok(c == 200 and r.get("ok") and (r.get("ans") or {}).get("v") == "yes" and r["ans"].get("ok"), "«Ja» schreibt (%d %s)" % (c, r))
            c, r = api("/api/tausch?area=all&folder=")
            c2, r2 = api("/api/tausch", {"action": "list", "area": "all", "folder": ""})
            got = json.dumps([r, r2], ensure_ascii=False)
            ok("Neu von Claude.md" in got, "Datei im Rucksack")
            c, r = api("/api/claude/rucksack", {"cid": cid, "id": card["id"], "yes": True})
            ok(c == 200 and not r.get("ok"), "zweimal: abgelehnt")
        if browser:
            browser_teil(base, api, bilder)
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
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_rucksack_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: ganzer Rucksack · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_rk_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: ganzer Rucksack: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
