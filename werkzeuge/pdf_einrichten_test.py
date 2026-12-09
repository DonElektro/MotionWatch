#!/usr/bin/env python3
"""Test «PDF lesen einrichten» (Teil 639zzzzzzzp): pdftotext / poppler-utils für Claude und «Vorlesen».

Nie das echte apt: MoveEye sucht apt-get, sudo und pdftotext im Test nur in MW_TEST_PDF_PATH, einem eigenen Ordner mit
nachgestellten Programmen (Python-Skripte). Das falsche apt-get schreibt jeden Aufruf in eine Datei und verhält sich nach
einer Modus-Datei: ok (legt ein falsches pdftotext an), lock, netz, langsam, unbekannt (erst nach «update» ok).

  A) im eigenen Prozess: Zeile in der Selbstdiagnose (fehlt / bereit), Claude liest ein PDF ohne pdftotext -> klare Meldung und
     Karte im Chat, Installation als root und über «sudo -n» (sudo will ein Passwort -> Meldung), apt belegt, kein Netz,
     Zeitlimit, «update» nur wenn nötig, nur das Paket poppler-utils, nie während eines Alarms, nie zweimal gleichzeitig, kein
     apt-get -> Meldung; danach liest Claude das PDF; einmal nach einem Update (Version gemerkt, nicht nochmals); Host: nur Meldung.
  B) über HTTP (+ --browser): Rechte (Gast / App-Schlüssel 403), Knopf im Chat und in der Selbstdiagnose, Handy 390 px + PC.

  python3 werkzeuge/pdf_einrichten_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import glob
import hashlib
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

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-pdf-1234567890"
APPKEY = "me_pdftest_0123456789abcdef"

FAKE_APT = r'''#!PY
import os, sys, time
d = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(d, "apt.log"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
try:
    mode = open(os.path.join(d, "mode")).read().strip()
except OSError:
    mode = "ok"
args = sys.argv[1:]
if args and args[0] == "update":
    open(os.path.join(d, "updated"), "w").close()
    sys.exit(0)
if mode == "lock":
    sys.stderr.write("E: Could not get lock /var/lib/dpkg/lock-frontend. It is held by process 1234 (apt)\n"); sys.exit(100)
if mode == "netz":
    sys.stderr.write("E: Failed to fetch http://deb.debian.org/x  Temporary failure resolving 'deb.debian.org'\n"); sys.exit(100)
if mode == "langsam":
    time.sleep(30); sys.exit(0)
if mode == "unbekannt" and not os.path.exists(os.path.join(d, "updated")):
    sys.stderr.write("E: Unable to locate package poppler-utils\n"); sys.exit(100)
if args[-1:] != ["poppler-utils"]:
    sys.stderr.write("falsches Paket\n"); sys.exit(1)
p = os.path.join(d, "pdftotext")
with open(p, "w") as f:
    f.write(open(os.path.join(d, "pdftotext.src")).read())
os.chmod(p, 0o755)
print("Setting up poppler-utils ...")
'''
FAKE_PDFTOTEXT = r'''#!PY
import sys
sys.stdout.write("PDF-INHALT: Wanderkarte Bergtal, Seite 1\n")
'''
FAKE_SUDO = r'''#!PY
import os, sys
d = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(d, "sudo.log"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
if sys.argv[1:2] != ["-n"]:
    sys.stderr.write("sudo ohne -n im Test\n"); sys.exit(1)
if os.path.exists(os.path.join(d, "sudo_pw")):
    sys.stderr.write("sudo: a password is required\n"); sys.exit(1)
os.execv(sys.argv[2], sys.argv[2:])
'''


def make_bin(d, sudo=True, apt=True):
    os.makedirs(d, exist_ok=True)
    for name, src, on in (("apt-get", FAKE_APT, apt), ("sudo", FAKE_SUDO, sudo), ("pdftotext.src", FAKE_PDFTOTEXT, True)):
        if not on:
            continue
        p = os.path.join(d, name)
        with open(p, "w") as f:
            f.write(src.replace("#!PY", "#!" + sys.executable, 1))
        os.chmod(p, 0o755)
    return d


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_werkzeuge_test as T
import pdf_einrichten_test as P
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_pdf_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, TZ, PDFT = ns["CFG"], ns["TZ"], ns["PDFT"]
B = os.environ["MW_TEST_PDF_PATH"]
cl = T.Cloud()
T.SCRIPT["PDF"] = [[("tool", "backpack_read", {"path": "karte.pdf"})], [("text", "Gelesen.")]]
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=P.KEY, blinki_cloud_model="claude-test-1", blinki_cloud_fmt="anthropic", tausch_on=True)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
ns["tausch_rate"] = lambda *a, **k: True
ns["hp_quiet"] = lambda: not QUIET.get("alarm")
QUIET = {"alarm": False}
def mode(m):
    open(os.path.join(B, "mode"), "w").write(m)
def apt_log():
    try:
        return open(os.path.join(B, "apt.log")).read().splitlines()
    except OSError:
        return []
def reset(m="ok"):
    for n in ("apt.log", "sudo.log", "pdftotext", "updated", "sudo_pw"):
        try:
            os.remove(os.path.join(B, n))
        except OSError:
            pass
    mode(m); PDFT.update(busy=False, err="", asked_t=0.0)
def hc():
    return [x for x in ns["health_check"]("de")["items"] if x["id"] == "pdf"][0]
reset()
ns["_pdf_root"] = lambda: True
# ---- 1. self-check: missing, button
x = hc()
ok(x["level"] == "off" and x["text"] == "fehlt" and x.get("action") == "pdf_tools" and "PDF-Lesen einrichten" in x["btn"] and x["title"] == "PDF lesen",
   "Selbstdiagnose: «PDF lesen: fehlt» mit Knopf (%s)" % x)
ok(ns["health_check"]("fr")["items"][-1]["title"] == "Lecture PDF" and [y for y in ns["health_check"]("rm")["items"] if y["id"] == "pdf"][0]["text"] == "manca",
   "Zeile auch fr / rm")
# ---- 2. Claude reads a PDF without pdftotext -> clear note, card
admin = {"key": "admin", "name": "Admin", "admin": True, "perms": set(ns["TZ_PERMS"]), "is_admin": True}
ns["tausch_list"](admin, "all", "", "de")
ok(ns["ccf_save_bytes"]("karte.pdf", b"%PDF-1.4 test\n%%EOF\n")[0], "PDF im Ordner «🤖 Claude»")
jj, ee = ns["cc_ask"]("", "PDF bitte lesen", None, "", "de", False)
T0 = time.time()
while jj is not None and not jj.get("fin") and time.time() - T0 < 30:
    time.sleep(0.05)
res = [r_ for q in cl.reqs for m_ in q["body"].get("messages") or [] if m_["role"] == "user" and isinstance(m_["content"], list)
       for r_ in m_["content"] if r_.get("type") == "tool_result"]
txt = json.dumps(res, ensure_ascii=False)
ok("pdftotext" in txt and "Set up PDF reading" in txt and "poppler-utils" in txt, "Claude bekommt die klare Meldung (%s)" % txt[:300])
s = ns["pdf_status"]("de")
ok(s["asked"] and not s["ready"] and s["can"] and "Claude wollte ein PDF lesen" in s["asked_text"], "Chat-Karte: «Claude wollte ein PDF lesen» + Knopf")
ok(not apt_log(), "kein apt ohne Knopf (nur Meldung)")
# ---- 3. never during an alarm
QUIET["alarm"] = True
st_, why = ns["pdf_install"]()
ok(not st_ and "alarm" in why and not apt_log(), "nie während eines Alarms (%s)" % why)
QUIET["alarm"] = False
# ---- 4. apt busy / no internet / too long -> friendly message, no crash
for m, word, de in (("lock", "busy", "beschäftigt"), ("netz", "internet", "Internet")):
    reset(m)
    st_, why = ns["pdf_install"](wait=True)
    s = ns["pdf_status"]("de")
    ok(st_ and not s["ready"] and word in PDFT["err"] and de in s["err"] and de in hc()["text"], "apt %s: freundliche Meldung (%s)" % (m, s["err"]))
ok(any("poppler-utils not installed" in x for x in logs), "Fehler im Protokoll")
reset("langsam"); ns["PDF_APT_S"] = 2
t0 = time.time(); ns["pdf_install"](wait=True)
ok(time.time() - t0 < 15 and "too long" in PDFT["err"], "Zeitlimit: apt abgebrochen (%.1f s, %s)" % (time.time() - t0, PDFT["err"]))
ns["PDF_APT_S"] = 300
# ---- 5. only update when needed, only this package
reset("unbekannt")
ns["pdf_install"](wait=True)
a = apt_log()
ok(a == ["install -y --no-install-recommends poppler-utils", "update", "install -y --no-install-recommends poppler-utils"] and ns["pdf_ready"](),
   "Paket unbekannt: einmal «apt-get update», dann installiert (%s)" % a)
ok(any("PDF reading: poppler-utils installed" in x for x in logs), "Erfolg im Protokoll")
x = hc()
ok(x["level"] == "ok" and x["text"] == "bereit" and "action" not in x, "Selbstdiagnose: «PDF lesen: bereit»")
# ---- 6. now Claude reads the PDF
n0 = len(cl.reqs)
jj, ee = ns["cc_ask"]("", "PDF bitte lesen", None, "", "de", False)
T0 = time.time()
while jj is not None and not jj.get("fin") and time.time() - T0 < 30:
    time.sleep(0.05)
txt = json.dumps([q["body"] for q in cl.reqs[n0:]], ensure_ascii=False)
ok("PDF-INHALT: Wanderkarte Bergtal" in txt, "danach liest Claude das PDF (falsches pdftotext)")
# ---- 7. sudo -n: password needed -> message; with rights -> via sudo
ns["_pdf_root"] = lambda: False
reset(); open(os.path.join(B, "sudo_pw"), "w").close()
ns["pdf_install"](wait=True)
sl = open(os.path.join(B, "sudo.log")).read().splitlines()
ok(sl and sl[0].startswith("-n ") and "rights" in PDFT["err"] and not apt_log(), "sudo will Passwort: «keine Rechte» (%s)" % PDFT["err"])
os.remove(os.path.join(B, "sudo_pw")); PDFT["err"] = ""
ns["pdf_install"](wait=True)
ok(ns["pdf_ready"]() and apt_log() == ["install -y --no-install-recommends poppler-utils"], "über «sudo -n» installiert")
# ---- 8. not twice at the same time; also not next to «Read aloud»
reset(); PDFT["busy"] = True
st_, why = ns["pdf_install"](); ok(not st_ and not apt_log(), "läuft schon: kein zweites apt")
PDFT["busy"] = False; ns["VL"]["inst"] = "running"
st_, why = ns["pdf_install"](); ok(not st_ and not apt_log(), "Vorlesen installiert gerade: kein zweites apt")
ns["VL"]["inst"] = ""
# ---- 9. after an update: once
reset()
os.environ["MW_TEST_PDF_AUTO"] = "1"
ok(ns["pdf_auto_due"](), "nach dem Update fällig")
QUIET["alarm"] = True
ok(ns["pdf_auto_tick"]() == "" and not apt_log(), "still: wartet während eines Alarms")
QUIET["alarm"] = False; ns["STATE"]["net"] = {"online": False}
ok(ns["pdf_auto_tick"]() == "" and not apt_log(), "still: wartet ohne Internet")
ns["STATE"]["net"] = {"online": True}
r = ns["pdf_auto_tick"]()
mk = json.load(open(os.path.join(ns["DATA_DIR"], "pdf_einrichten.json")))
ok(r == "ok" and ns["pdf_ready"]() and mk["ver"] == ns["APP_VERSION"] and any("automatically after the update" in x for x in logs), "still nach dem Update: installiert, Version gemerkt")
reset()
ok(not ns["pdf_auto_due"]() and ns["pdf_auto_tick"]() == "not needed" and not apt_log(), "dieselbe Version: nicht nochmals")
mk["ver"] = "0.0.1"; json.dump(mk, open(os.path.join(ns["DATA_DIR"], "pdf_einrichten.json"), "w"))
mode("netz"); r = ns["pdf_auto_tick"]()
ok("internet" in r and not ns["pdf_auto_due"](), "neues Update, apt ohne Netz: einmal versucht, gemerkt (%s)" % r)
# ---- 10. no apt-get
reset(); os.rename(os.path.join(B, "apt-get"), os.path.join(B, "apt-get.weg"))
st_, why = ns["pdf_install"]()
ok(not st_ and "apt-get" in why and not ns["pdf_auto_due"](), "kein apt-get: Meldung, kein stiller Versuch")
os.rename(os.path.join(B, "apt-get.weg"), os.path.join(B, "apt-get"))
# ---- 11. host: only a message
ns["HOST"]["on"] = True
st_, why = ns["pdf_install"](); s = ns["pdf_status"]("de")
ok(not st_ and not apt_log() and s["host"] and not s["can"] and "Betreiber" in s["note"] and not ns["pdf_auto_due"](), "Host: nichts installiert, nur Meldung")
ok("web space" in ns["pdf_missing_note"]() and "installs nothing" in ns["pdf_missing_note"](), "Host: Meldung für Claude")
x = hc(); ok("action" not in x and "Betreiber" in x["tip"], "Host: Selbstdiagnose ohne Knopf")
ns["HOST"]["on"] = False
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Meldung, Installation (root / sudo), Fehlerfälle, nach dem Update, Host", flush=True)
    b = make_bin(os.path.join(tmp, "abin"))
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp, MW_TEST_PDF_PATH=b)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    import claude_werkzeuge_test as T
    cl = T.Cloud()
    b = make_bin(os.path.join(tmp, "bbin"))
    with open(os.path.join(b, "mode"), "w") as f:
        f.write("ok")
    os.environ["MW_TEST_PDF_PATH"] = b                       # K.start_mw passes os.environ on
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1", "blinki_cloud_key": KEY,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/pdf_tools?lang=de")
        ok(c == 200 and r.get("ok") and r["can"] and r["text"] == "fehlt", "GET /api/pdf_tools: fehlt, kann (%s)" % r)
        c, _r = api("/api/pdf_tools", {"action": "install"}, "gast", "gast-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/pdf_tools", data=b'{"action": "install"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c2 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c2 = e.code
        ok(c == 403 and c2 == 403 and not os.path.exists(os.path.join(b, "apt.log")), "Gast / App-Schlüssel: gesperrt, kein apt (%d, %d)" % (c, c2))
        c, r = api("/api/claude/state?lang=de")
        ok(c == 200 and (r.get("state") or {}).get("pdf", {}).get("text") == "fehlt", "Chat-Zustand kennt «PDF lesen»")
        c, r = api("/api/health?lang=de")
        ok(any(x["id"] == "pdf" and x.get("action") == "pdf_tools" for x in r.get("items") or []), "/api/health: Zeile mit Knopf")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                    for fn in ("pdftotext", "apt.log"):
                        try:
                            os.remove(os.path.join(b, fn))
                        except OSError:
                            pass
                    ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_function("() => !document.getElementById('cc-tl').hidden", timeout=30000)
                    K.weg(pg)
                    pg.locator("#cc-tl > summary").click(); pg.wait_for_timeout(300)
                    btn = pg.locator(".cc-pdfrow button")
                    ok(btn.count() == 1 and "PDF-Lesen einrichten" in btn.inner_text(), "%s: Chat «⚙️ Werkzeuge»: Zeile PDF lesen + Knopf" % name)
                    pg.locator(".cc-pdfrow").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "pdf_chat_%s.png" % name))
                    btn.click()
                    pg.wait_for_function("() => /✓/.test(document.querySelector('.cc-pdfrow') && document.querySelector('.cc-pdfrow').textContent || '')", timeout=30000)
                    ok(os.path.exists(os.path.join(b, "pdftotext")), "%s: Knopf im Chat installiert (nachgestellt)" % name)
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    # the self-check of the main page
                    os.remove(os.path.join(b, "pdftotext"))
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    pg.goto(base + "/settings", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.evaluate("() => { if (window.healthOpen) healthOpen(); }")
                    pg.wait_for_function("() => [...document.querySelectorAll('#h-list button')].some(b => /PDF/.test(b.textContent))", timeout=30000)
                    K.weg(pg)
                    find = "[...document.querySelectorAll('#h-list button')].find(b => /PDF/.test(b.textContent))"
                    pg.evaluate("() => { const b = %s; if (b) b.scrollIntoView({block: 'center'}); }" % find); pg.wait_for_timeout(400)
                    pg.screenshot(path=os.path.join(bilder, "pdf_selbstdiagnose_%s.png" % name))
                    pg.evaluate("() => %s.click()" % find)          # the list is rebuilt every few seconds: click in one step
                    pg.wait_for_function("() => [...document.querySelectorAll('#h-list .hrow')].some(r => /PDF lesen/.test(r.textContent) && /bereit/.test(r.textContent))", timeout=30000)
                    ok(True, "%s: Knopf in der Selbstdiagnose installiert, Zeile «bereit»" % name)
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
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "pdf_einrichten_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("PDF lesen einrichten · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_pdf_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("PDF lesen einrichten: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
